from __future__ import print_function

import logging
from datetime import timedelta

from django import http
from django.contrib import messages
from django.contrib.auth.mixins import UserPassesTestMixin
from django.core.exceptions import ValidationError
from django.http import Http404, HttpResponseRedirect, JsonResponse
from django.shortcuts import render, get_object_or_404, redirect
from django.utils import timezone
from django.views import View

from app import slack
from app.hackathon_variables import MAX_REIMBURSEMENTS_UNTIL_WAITLIST
from app.slack import SlackInvitationException
from app.utils import reverse, hacker_tabs, generateGTicketUrl, isset
from app.views import TabsView
from applications import models, emails, forms
from reimbursement.models import RE_WAITLISTED, Reimbursement
from user.mixins import IsHackerMixin, DashboardMixin
from user import models as userModels
from reimbursement import emails as reimb_emails

from django.conf import settings

VIEW_APPLICATION_TYPE = {
    userModels.USR_HACKER: models.HackerApplication,
    userModels.USR_VOLUNTEER: models.VolunteerApplication,
    userModels.USR_MENTOR: models.MentorApplication,
}

VIEW_APPLICATION_FORM_TYPE = {
    userModels.USR_HACKER: forms.HackerApplicationForm,
    userModels.USR_VOLUNTEER: forms.VolunteerApplicationForm,
    userModels.USR_MENTOR: forms.MentorApplicationForm,
}


def check_application_exists(user, uuid):
    try:
        application = VIEW_APPLICATION_TYPE.get(
            user.type, models.HackerApplication
        ).objects.get(user=user)
    except (
        models.HackerApplication.DoesNotExist,
        models.VolunteerApplication.DoesNotExist,
        models.SponsorApplication.DoesNotExist,
        models.MentorApplication.DoesNotExist,
    ):
        raise Http404
    if not application or uuid != application.uuid_str:
        raise Http404


class ConfirmApplication(IsHackerMixin, UserPassesTestMixin, View):
    def test_func(self):
        check_application_exists(self.request.user, self.kwargs.get("id", None))
        return True

    def get(self, request, *args, **kwargs):
        Application = VIEW_APPLICATION_TYPE.get(
            self.request.user.type, models.HackerApplication
        )
        application = Application.objects.get(user=request.user)
        msg = None
        if application.can_confirm():
            msg = emails.create_confirmation_email(application, self.request)
        try:
            application.confirm()
        except Exception:
            raise Http404

        if msg:
            msg.send()
            if application.user.is_hacker() and application.reimb:
                if Reimbursement.objects.count() > MAX_REIMBURSEMENTS_UNTIL_WAITLIST:
                    application.user.reimbursement.status = RE_WAITLISTED
                    application.user.reimbursement.save()
                else:
                    reimb_msg = reimb_emails.create_travel_tickets_upload_email(
                        application.user.reimbursement, request
                    )
                    reimb_msg.send()
            try:
                slack.send_slack_invite(request.user.email)
            # Ignore if we can't send, it's only optional
            except SlackInvitationException as e:
                logging.error(e)

        return http.HttpResponseRedirect(reverse("dashboard"))


class CancelApplication(IsHackerMixin, UserPassesTestMixin, TabsView):
    template_name = "cancel.html"

    def test_func(self):
        check_application_exists(self.request.user, self.kwargs.get("id", None))
        return True

    def get_back_url(self):
        return reverse("dashboard")

    def get_context_data(self, **kwargs):
        context = super(CancelApplication, self).get_context_data(**kwargs)

        Application = VIEW_APPLICATION_TYPE.get(
            self.request.user.type, models.HackerApplication
        )

        application = Application.objects.get(user=self.request.user)
        context.update(
            {
                "application": application,
            }
        )
        if application.status == models.APP_CANCELLED:
            context.update(
                {
                    "error": "Thank you for responding. We're sorry you won't be able to make it."
                    " Hope to see you next edition!"
                }
            )
        elif application.status == models.APP_EXPIRED:
            context.update({"error": "Unfortunately your invite has expired."})
        elif not application.can_be_cancelled():
            context.update(
                {
                    "error": "You found a glitch! You can't cancel this invitation. Is this the question for 42?",
                    "application": None,
                }
            )
        return context

    def post(self, request, *args, **kwargs):
        Application = VIEW_APPLICATION_TYPE.get(
            self.request.user.type, models.HackerApplication
        )

        application = Application.objects.get(user=self.request.user)
        try:
            application.cancel()
        except ValidationError:
            pass

        return http.HttpResponseRedirect(reverse("dashboard"))


def get_deadline(application):
    last_updated = application.status_update_date
    if application.status == models.APP_INVITED:
        deadline = last_updated + timedelta(days=5)
    else:
        deadline = last_updated + timedelta(days=1)
    return deadline


def is_ajax(request):
    return request.headers.get("X-Requested-With") == "XMLHttpRequest"


def form_errors_response(form):
    errors = {
        field: [error["message"] for error in field_errors]
        for field, field_errors in form.errors.get_json_data().items()
    }
    return JsonResponse({"errors": errors}, status=400)


class ApplicationDashboard(DashboardMixin, TabsView):
    template_name = "dashboard.html"

    def get_current_tabs(self):
        return hacker_tabs(self.request.user)

    def get_context_data(self, **kwargs):
        context = super(ApplicationDashboard, self).get_context_data(**kwargs)
        Application = VIEW_APPLICATION_TYPE.get(
            self.request.user.type, models.HackerApplication
        )
        ApplicationForm = VIEW_APPLICATION_FORM_TYPE.get(
            self.request.user.type, forms.HackerApplicationForm
        )
        try:
            draft = models.DraftApplication.objects.get(user=self.request.user)
            dict = draft.get_dict()
            app = Application({"dict": dict})
            form = ApplicationForm(instance=app)
        except Exception:
            form = ApplicationForm()
        context.update(
            {
                "form": form,
                "is_hacker": self.request.user.is_hacker(),
                "app_type": self.request.user.type,
            }
        )
        try:
            application = Application.objects.get(user=self.request.user)
            deadline = get_deadline(application)
            context.update(
                {
                    "invite_timeleft": deadline - timezone.now(),
                    "application": application,
                }
            )
            if self.request.user.type == userModels.USR_HACKER:
                context.update(
                    {
                        "confirm_form": forms.ConfirmationInvitationForm(
                            instance=application
                        )
                    }
                )
            # Google Wallet Pass API
            context.update({"gwallet_enabled": settings.GOOGLE_WALLET_ENABLED})
            if (
                isset(application)
                and application.status == models.APP_CONFIRMED
                and settings.GOOGLE_WALLET_ENABLED
            ):
                # Google Wallet Pass API
                context.update({"gwallet_enabled": settings.GOOGLE_WALLET_ENABLED})
                if (
                    application.status == models.APP_CONFIRMED
                    and settings.GOOGLE_WALLET_ENABLED
                ):
                    context.update(
                        {"gwalleturl": generateGTicketUrl(application.uuid_str)}
                    )
                    # generate a google pay ticket entrance with a QR code
        except Exception as e:
            # We ignore this as we are okay if the user has not created an application yet
            print(e)

        return context

    def post(self, request, *args, **kwargs):
        action = self.request.POST.get("action", None)
        if action == "confirm" and request.user.application is not None:
            return self.confirm_application(request, request.user.application)
        ApplicationForm = VIEW_APPLICATION_FORM_TYPE.get(
            self.request.user.type, forms.HackerApplicationForm
        )

        new_application = True
        try:
            form = ApplicationForm(
                request.POST, request.FILES, instance=request.user.application
            )
            new_application = False
        except Exception:
            form = ApplicationForm(request.POST, request.FILES)
        print("is valid:", form.is_valid())
        print("form errors: ", form.errors)
        if form.is_valid():
            email_subscribe = form.cleaned_data.get("email_subscribe", False)
            cvs_edition = "cvs_edition" in form.data
            application = form.save(commit=False)
            application.user = request.user
            if email_subscribe:
                application.user.email_subscribed = email_subscribe
                application.user.save()
            if cvs_edition:
                application.user.cvs_edition = cvs_edition
                application.user.save()
            if new_application:
                messages.success(
                    request,
                    "We have now received your application. "
                    "Processing your application will take some time, so please be patient.",
                )
            else:
                print("Application changes saved successfully!")
                messages.success(request, "Application changes saved successfully!")
            if user_is_in_blacklist(application.user):
                application.set_blacklist()
            application.save()

            if is_ajax(request):
                return JsonResponse({"redirect": reverse("root")})
            return HttpResponseRedirect(reverse("root"))
        else:
            if is_ajax(request):
                return form_errors_response(form)
            c = self.get_context_data()
            c.update({"form": form})
            return render(request, self.template_name, c)

    def confirm_application(self, request, application):
        if request.user.type != userModels.USR_HACKER:
            return redirect(reverse("confirm_app", kwargs={"id": application.uuid_str}))
        form = forms.ConfirmationInvitationForm(request.POST, instance=application)
        if form.is_valid():
            request.user.mlh_subscribed = form.cleaned_data.get("mlh_subscribe", False)
            form.save()
            request.user.save()
            return redirect(reverse("confirm_app", kwargs={"id": application.uuid_str}))
        c = self.get_context_data()
        c.update({"confirm_form": form})
        return render(request, self.template_name, c)


class ApplicationEditView(IsHackerMixin, TabsView):
    template_name = "application.html"

    def get_current_tabs(self):
        return hacker_tabs(self.request.user)

    def get_context_data(self, **kwargs):
        context = super(ApplicationEditView, self).get_context_data(**kwargs)

        Application = VIEW_APPLICATION_TYPE.get(
            self.request.user.type, models.HackerApplication
        )
        ApplicationForm = VIEW_APPLICATION_FORM_TYPE.get(
            self.request.user.type, forms.HackerApplicationForm
        )

        application = get_object_or_404(Application, user=self.request.user)
        deadline = get_deadline(application)
        form = ApplicationForm(instance=application)
        form.fields["email_subscribe"].initial = self.request.user.email_subscribed
        if not application.can_be_edit(app_type=self.request.user.type):
            form.set_read_only()
        context.update(
            {
                "invite_timeleft": deadline - timezone.now(),
                "form": form,
                "is_hacker": self.request.user.is_hacker(),
                "app_type": self.request.user.type,
            }
        )
        return context

    def post(self, request, *args, **kwargs):
        ApplicationForm = VIEW_APPLICATION_FORM_TYPE.get(
            self.request.user.type, forms.HackerApplicationForm
        )
        try:
            form = ApplicationForm(
                request.POST, request.FILES, instance=request.user.application
            )
        except Exception:
            form = ApplicationForm(request.POST, request.FILES)
        if form.is_valid():
            email_subscribe = form.cleaned_data.get("email_subscribe", False)
            cvs_edition = "cvs_edition" in form.data

            application = form.save(commit=False)
            application.user = request.user
            application.user.email_subscribed = email_subscribe
            application.user.save()

            if cvs_edition:
                application.user.cvs_edition = cvs_edition
                application.user.save()
            application.cvs_edition = cvs_edition
            application.save()
            messages.success(request, "Application changes saved successfully!")

            if is_ajax(request):
                return JsonResponse({"redirect": reverse("application")})
            return HttpResponseRedirect(reverse("application"))
        else:
            if is_ajax(request):
                return form_errors_response(form)
            c = self.get_context_data()
            c.update({"form": form})
            return render(request, self.template_name, c)


def user_is_in_blacklist(user):
    result = True
    blacklist_user = models.BlacklistUser.objects.filter(email=user.email).first()
    if not blacklist_user:
        blacklist_user = models.BlacklistUser.objects.filter(name=user.name).first()
        if not blacklist_user:
            result = False
    return result
