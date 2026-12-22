from .base import *
from .base import _BaseApplicationForm


class HackerApplicationForm(_BaseApplicationForm):
    bootstrap_field_info = {
        "🎓 Education Info": {
            "fields": [
                {"name": "kind_studies", "space": 12},
                {"name": "university", "space": 12},
                {"name": "degree", "space": 12},
                {"name": "graduation_year", "space": 12},
                {"name": "graduation_month", "space": 12},
            ],
            "description": "Hey there! Before we begin, as a student hackathon we need some information on your education background.",
        },
        "👤 Personal Info": {
            "fields": [
                {"name": "origin", "space": 12},
                {"name": "phone_number", "space": 12},
                {"name": "under_age", "space": 12},
                {"name": "favourite_emoji", "space": 12},
                {"name": "gender", "space": 12},
                {"name": "other_gender", "space": 12},
            ],
            "description": "Mind telling us a little more about you?",
        },
        "🚚 Logistics Info": {
            "fields": [
                {"name": "discover", "space": 12},
                {"name": "tshirt_size", "space": 12},
                {"name": "diet", "space": 12},
            ],
            "description": "To prepare the best event for you, we need to have a bit more of context about you!",
        },
        "🏆 Hackathons": {
            "fields": [
                {"name": "description", "space": 12},
                {"name": "first_timer", "space": 12},
                {"name": "projects", "space": 12},
            ],
            "description": "Let us know your goals at HackUPC, and what your experience is in similar events! Tell us why you stand out from the rest of the hackers!",
        },
        "💻 Show us what you've built": {
            "fields": [
                {"name": "github", "space": 12},
                {"name": "devpost", "space": 12},
                {"name": "linkedin", "space": 12},
                {"name": "site", "space": 12},
                {"name": "resume", "space": 12},
            ],
            "description": "Cool projects? Hackathon wins? Responsive websites? Feel free to brag about it and let us see your technical skills!",
        },
        "📜 HackUPC Policies": {
            "fields": [
                {"name": "cvs_edition", "space": 12},
                {"name": "email_subscribe", "space": 12},
                {"name": "terms_and_conditions", "space": 12},
            ],
        },
    }

    # make phone mandatory, override the base form
    phone_number = forms.CharField(
        required=True,
        widget=forms.TextInput(
            attrs={"class": "form-control", "placeholder": "+#########"}
        ),
        label="Phone number",
        help_text="Don't worry, we won't call you or use it to contact you.",
    )

    github = social_media_field("github", "https://github.com/biene")
    devpost = social_media_field("devpost", "https://devpost.com/biene")
    linkedin = social_media_field("linkedin", "https://www.linkedin.com/in/biene")
    site = social_media_field("site", "https://biene.space")

    online = common_online()

    def clean_phone_number(self):
        data = self.cleaned_data["phone_number"]
        if not data:
            raise forms.ValidationError("Please enter a valid phone number.")
        return data

    def clean_resume(self):
        resume = self.cleaned_data["resume"]
        size = getattr(resume, "_size", 0)
        if size > settings.MAX_UPLOAD_SIZE:
            raise forms.ValidationError(
                "Please keep resume size under %s. Current filesize %s"
                % (filesizeformat(settings.MAX_UPLOAD_SIZE), filesizeformat(size))
            )
        return resume

    def clean_shirt_size(self):
        data = self.cleaned_data["tshirt_size"]
        print("shirt size")
        print(data)
        if not data or data == "":
            raise forms.ValidationError("Please select a size.")
        return data

    def clean_diet(self):
        data = self.cleaned_data["diet"]
        print("diet")
        print(data)
        if not data or data == "":
            raise forms.ValidationError("Please select a diet.")
        return data

    def clean_github(self):
        data = self.cleaned_data["github"]
        validate_url(data, "github.com")
        return data

    def clean_devpost(self):
        data = self.cleaned_data["devpost"]
        validate_url(data, "devpost.com")
        return data

    def clean_linkedin(self):
        data = self.cleaned_data["linkedin"]
        validate_url(data, "linkedin.com")
        return data

    def clean_projects(self):
        data = self.cleaned_data["projects"]
        first_timer = self.cleaned_data["first_timer"]
        if not first_timer and not data:
            raise forms.ValidationError(
                "Please fill this in order for us to know you a bit better."
            )
        return data

    def clean_kind_studies(self):
        data = self.cleaned_data["kind_studies"]
        if not data or data == "":
            raise forms.ValidationError("Please select your current studies.")
        return data

    first_timer = common_first_timer()

    kind_studies = forms.ChoiceField(
        required=True,
        label="What kind of studies are you currently pursuing?",
        choices=([("", "- Select an option -")] + models.constants.KIND_STUDIES),
        widget=forms.Select(attrs={"class": "form-control"}),
    )

    university = common_university()

    degree = common_degree()

    cvs_edition = forms.BooleanField(
        required=False,
        label='I authorize "Hackers at UPC" to share my CV with HackUPC 2026 Sponsors.',
    )

    def __init__(
        self,
        data=None,
        files=None,
        auto_id="id_%s",
        prefix=None,
        initial=None,
        error_class=ErrorList,
        label_suffix=None,
        empty_permitted=False,
        instance=None,
        use_required_attribute=None,
    ):
        super().__init__(
            data,
            files,
            auto_id,
            prefix,
            initial,
            error_class,
            label_suffix,
            empty_permitted,
            instance,
            use_required_attribute,
        )
        self.fields["resume"].required = True
        self.fields["favourite_emoji"].required = True
        self.fields["gender"].required = False
        self.fields["graduation_year"].choices = models.YEARS_SELECT
        self.fields["graduation_month"].choices = models.MONTHS_SELECT
        if self.instance._state.adding:
            self.initial["graduation_year"] = ""

    def clean_cvs_edition(self):
        cc = self.cleaned_data.get("cvs_edition", False)
        return cc

    def clean_graduation_month(self):
        month = self.cleaned_data.get("graduation_month")
        year = self.cleaned_data.get("graduation_year")
        if year != models.GRADUATION_MONTH_YEAR:
            return None
        if not month:
            raise forms.ValidationError("Choose your graduation month, please")
        return month

    def clean_reimb(self):
        reimb = self.cleaned_data.get("reimb", False)
        deadline = getattr(settings, "REIMBURSEMENT_DEADLINE", False)
        if reimb and deadline and deadline <= timezone.now():
            raise forms.ValidationError(
                "Reimbursement applications are now closed. Trying to hack us?"
            )
        return reimb

    def get_bootstrap_field_info(self):
        fields = super().get_bootstrap_field_info()
        discord = getattr(settings, "DISCORD_HACKATHON", False)
        hybrid = getattr(settings, "HYBRID_HACKATHON", False)

        education_info_fields = fields["🎓 Education Info"]["fields"]
        personal_info_fields = fields["👤 Personal Info"]["fields"]
        logistics_info_fields = fields["🚚 Logistics Info"]["fields"]
        hackathons_fields = fields["🏆 Hackathons"]["fields"]
        show_us_what_youve_built_fields = fields["💻 Show us what you've built"][
            "fields"
        ]
        polices_fields = fields["📜 HackUPC Policies"]["fields"]
        personal_info_fields.append({"name": "online", "space": 12})
        if not hybrid:
            self.fields["online"].widget = forms.HiddenInput()

        if not discord:
            logistics_info_fields.extend(
                [
                    {"name": "other_diet", "space": 12},
                ]
            )
            polices_fields.append({"name": "diet_notice", "space": 12})

        deadline = getattr(settings, "REIMBURSEMENT_DEADLINE", False)
        r_enabled = getattr(settings, "REIMBURSEMENT_ENABLED", False)

        # Fields that we only need the first time the hacker fills the application
        # https://stackoverflow.com/questions/9704067/test-if-django-modelform-has-instance

        fields["📜 HackUPC Policies"] = {
            "fields": polices_fields,
            "description": '<p style="color: margin-top: 1em;display: block;'
            'margin-bottom: 1em;line-height: 1.25em;">We, Hackers at UPC, '
            "process your information to organize an awesome hackathon. It "
            "will also include images and videos of yourself during the event. "
            "Your data will be used for admissions mainly. We may also reach "
            "out to you (sending you an e-mail) about other events that we are "
            "organizing and that are of a similar nature to those previously "
            "requested by you. For more information on the processing of your "
            "personal data and on how to exercise your rights of access, "
            "rectification, suppression, limitation, portability and opposition "
            "please visit our Privacy and Cookies Policy.</p>",
        }
        return fields

    class Meta(_BaseApplicationForm.Meta):
        model = models.HackerApplication
        extensions = getattr(settings, "SUPPORTED_RESUME_EXTENSIONS", None)

        help_texts = {
            "gender": "This is for demographic purposes. You can skip this question if you want.",
            "graduation_year": "Please note that if you graduated more than a year ago you aren't allowed to participate",
            "degree": "What's your major/degree?",
            "other_diet": "Please note that the logistics team needs this information to ensure we can do our best to accommodate everyone’s needs. However, if dietary requirements are not clearly justified or specified in advance, it may be impossible for us to provide the appropriate options.",
            "favourite_emoji": "Type a single emoji"
            '<span class="emoji-picker-open"> or <button type="button" class="btn btn-default btn-sm" '
            'id="emoji_picker_button" aria-expanded="false">choose one</button></span>'
            '<div class="emoji-picker-panel" id="emoji_picker" style="display: none;"></div>',
            "description": "<span id='description_char_count'></span><br>"
            "Be original! Using AI to answer this question might penalize your application.",
            "projects": "Tell us about your personal projects, awards, or any work that you are proud of.   <br>"
            "<span id='projects_char_count'></span>",
            "resume": "Accepted file formats: %s"
            % (", ".join(extensions) if extensions else "Any"),
            "origin": "If you don’t see your city, choose the closest one! <br> Please type following this schema: <strong>city, province, country</strong>",
        }

        class CustomSelect(forms.Select):
            def create_option(
                self, name, value, label, selected, index, subindex=None, attrs=None
            ):
                if index == 0:
                    attrs = {"disabled": "disabled"}
                return super().create_option(
                    name, value, label, selected, index, subindex=subindex, attrs=attrs
                )

        def clean_discover(self):
            discover = self.cleaned_data.get("discover")
            if discover == "":
                raise forms.ValidationError("Please select an option.")
            return discover

        discover_choices = (
            ("", "- Select an option -"),
            (1, "HackUPC's social media"),
            (2, "Through your university (social media, emails...)"),
            (3, "Friends"),
            (4, "Posters"),
            (5, "Other hackathons"),
            (6, "Online ads"),
            (7, "Past editions"),
            (8, "Other"),
        )

        widgets = {
            "origin": forms.TextInput(attrs={"autocomplete": "off"}),
            "description": forms.Textarea(
                attrs={"rows": 3, "cols": 40, "id": "description"}
            ),
            "projects": forms.Textarea(attrs={"rows": 3, "cols": 40, "id": "projects"}),
            "favourite_emoji": forms.TextInput(attrs={"autocomplete": "off"}),
            "discover": CustomSelect(choices=discover_choices),
            "tshirt_size": forms.Select(),
            "diet": forms.Select(),
            "graduation_year": forms.Select(attrs={"data-month-year": models.GRADUATION_MONTH_YEAR}),
            "graduation_month": forms.Select(),
        }

        labels = {
            "gender": "What gender do you identify as?",
            "other_gender": "Self-describe",
            "graduation_year": "What year are you expecting to graduate?",
            "graduation_month": "What month are you expecting to graduate?",
            "tshirt_size": "What's your t-shirt size?",
            "diet": "Dietary requirements",
            "phone_number": "Phone number",
            "favourite_emoji": "What's your favourite emoji?",
            "discover": "How did you hear about us?",
            "origin": "Where are you joining us from?",
            "description": "Why are you excited about %s?" % settings.HACKATHON_NAME,
            "projects": "What projects have you worked on?",
            "resume": "Upload your resume",
        }
