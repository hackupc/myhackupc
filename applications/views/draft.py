from django.forms import MultipleChoiceField
from django.http import JsonResponse

from applications import models, forms
from applications.views.application import VIEW_APPLICATION_TYPE, VIEW_APPLICATION_FORM_TYPE
from user.mixins import is_hacker


@is_hacker
def save_draft(request):
    Application = VIEW_APPLICATION_TYPE.get(request.user.type, models.HackerApplication)
    ApplicationForm = VIEW_APPLICATION_FORM_TYPE.get(
        request.user.type, forms.HackerApplicationForm
    )
    d = models.DraftApplication()
    d.user = request.user
    fields = ApplicationForm().fields
    form_keys = set(fields.keys())
    valid_keys = set([field.name for field in Application()._meta.get_fields()])
    d.save_dict(
        dict(
            (k, request.POST.getlist(k) if isinstance(fields.get(k), MultipleChoiceField) else v)
            for k, v in request.POST.items()
            if k in valid_keys.intersection(form_keys) and v
        )
    )
    d.save()
    return JsonResponse({"saved": True})
