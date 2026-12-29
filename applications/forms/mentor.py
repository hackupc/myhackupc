from .base import *
from .base import _BaseApplicationForm


class MentorApplicationForm(_BaseApplicationForm):
    first_timer = common_first_timer()
    # university = common_university()
    degree = forms.CharField(
        required=False,
        max_length=70,
        label="What's your major/degree?",
        help_text="Current or most recent degree you've received",
        widget=forms.TextInput(
            attrs={"class": "typeahead-degrees", "autocomplete": "off"}
        ),
    )
    # Mandatory social fields
    linkedin = social_required("linkedin", "https://www.linkedin.com/in/john_biene")

    # Socials
    github = social_media_field("github", "https://github.com/johnBiene")
    devpost = social_media_field("devpost", "https://devpost.com/JohnBiene")
    site = social_media_field("site", "https://biene.space")

    online = common_online()

    valid = forms.BooleanField(
        required=False,
        widget=forms.HiddenInput(),
        initial=True,
    )

    gender = forms.ChoiceField(
        required=True,
        choices=[("", "- Select an option -")] + list(models.GENDERS),
        label="What gender do you identify as?",
        widget=forms.Select(),
    )

    def clean_first_time_mentor(self):
        data = self.cleaned_data["first_time_mentor"]
        if data:
            return data
        else:
            return False

    def clean_resume(self):
        resume = self.cleaned_data["resume"]
        size = getattr(resume, "_size", 0)
        if size > settings.MAX_UPLOAD_SIZE:
            raise forms.ValidationError(
                "Please keep resume size under %s. Current filesize %s"
                % (filesizeformat(settings.MAX_UPLOAD_SIZE), filesizeformat(size))
            )
        return resume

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

    def clean_shirt_size(self):
        data = self.cleaned_data["tshirt_size"]
        if not data or data == "":
            raise forms.ValidationError("Please select a size.")
        return data

    def clean_diet(self):
        data = self.cleaned_data["diet"]
        if not data or data == "":
            raise forms.ValidationError("Please select a diet.")
        return data

    def clean_projects(self):
        data = self.cleaned_data["projects"]
        first_timer = self.cleaned_data["first_timer"]
        if not first_timer and not data:
            raise forms.ValidationError(
                "Please fill this in order for us to know you a bit better."
            )
        return data

    first_time_mentor = forms.TypedChoiceField(
        required=False,
        label="Have you participated as mentor in past HackUPC editions?",
        coerce=lambda x: x == "True",
        choices=((False, "No"), (True, "Yes")),
        widget=forms.RadioSelect,
    )

    occupation = forms.ChoiceField(
        required=True,
        label="Are you studying or working?",
        choices=models.OCCUPATIONS,
        widget=forms.RadioSelect,
    )

    company = forms.CharField(
        required=False,
        help_text="Backend developer, DevOps…",
        label="What is your current role or most recent role?",
    )

    # university = forms.CharField(
    #    initial="NA", widget=forms.HiddenInput(), required=False
    # )

    graduation_year = forms.ChoiceField(
        required=False,
        choices=models.YEARS_SELECT,
        help_text="What year have you graduated on or when will you graduate",
        label="What year are you expecting to graduate?",
        widget=forms.Select(attrs={"data-month-year": models.GRADUATION_MONTH_YEAR}),
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["resume"].required = True
        self.fields["graduation_month"].choices = models.MONTHS_SELECT
        if self.instance._state.adding:
            self.initial["graduation_year"] = ""

    bootstrap_field_info = {
        "👤 Personal Info": {
            "fields": [
                {"name": "origin", "space": 12},
                {"name": "gender", "space": 12},
                {"name": "other_gender", "space": 12},
                {"name": "under_age", "space": 12},
                {"name": "lennyface", "space": 12},
            ],
            "description": "Hey there, before we begin we would like to know a little more about you.",
        },
        "🎓 Background Info": {
            "fields": [
                {"name": "occupation", "space": 12},
                {"name": "company", "space": 12},
                # {"name": "university", "space": 12},
                {"name": "degree", "space": 12},
                {"name": "graduation_year", "space": 12},
                {"name": "graduation_month", "space": 12},
                {"name": "english_level", "space": 12},
                {"name": "fluent", "space": 12},
                {"name": "experience", "space": 12},
            ],
            "description": "Mind telling us a little more about your background?",
        },
        "🚚 Logistics Info": {
            "fields": [
                {"name": "tshirt_size", "space": 12},
                {"name": "attendance", "space": 12},
                {"name": "diet", "space": 12},
            ],
            "description": "To prepare for the event, we would appreciate you giving us this information.",
        },
        "💻 Show us what you've built": {
            "fields": [
                {"name": "linkedin", "space": 12},
                {"name": "site", "space": 12},
                {"name": "github", "space": 12},
                {"name": "devpost", "space": 12},
                {"name": "resume", "space": 12},
            ],
            "description": "Show us your work! We want to know more about you.",
        },
        "🏆 Hackathons": {
            "fields": [
                {"name": "why_mentor", "space": 12},
                {"name": "first_timer", "space": 12},
                {"name": "first_time_mentor", "space": 12},
                {"name": "which_hack", "space": 12},
                {"name": "participated", "space": 12},
            ],
            "description": "Let us know what your experience is in similar events!",
        },
    }

    def mentor(self):
        return True

    def get_bootstrap_field_info(self):
        fields = super().get_bootstrap_field_info()
        discord = getattr(settings, "DISCORD_HACKATHON", False)
        hybrid = getattr(settings, "HYBRID_HACKATHON", False)
        logistics_info_fields = fields["🚚 Logistics Info"]["fields"]
        polices_fields = [
            {"name": "terms_and_conditions", "space": 12},
            {"name": "email_subscribe", "space": 12},
        ]
        logistics_info_fields.append({"name": "online", "space": 12})
        if not hybrid:
            self.fields["online"].widget = forms.HiddenInput()
        if not discord:
            logistics_info_fields.extend(
                [
                    {"name": "other_diet", "space": 12},
                ]
            )
            polices_fields.append({"name": "diet_notice", "space": 12})
        # Fields that we only need the first time the hacker fills the application
        # https://stackoverflow.com/questions/9704067/test-if-django-modelform-has-instance

        fields["HackUPC Policies"] = {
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

    def clean(self):
        data = self.cleaned_data["which_hack"]
        mentor = self.cleaned_data["first_time_mentor"]
        if mentor and not data:
            self.add_error("which_hack", "Choose the hackathons you mentored")
        occupation = self.cleaned_data.get("occupation")
        if occupation in (models.OCC_STUDYING, models.OCC_BOTH):
            # if not self.cleaned_data["university"]:
            #    self.add_error("university", "Type your university, please")
            if not self.cleaned_data.get("degree"):
                self.add_error("degree", "Type your degree, please")
            year = self.cleaned_data.get("graduation_year")
            if not year:
                self.add_error("graduation_year", "Choose your graduation year, please")
            if not year or int(year) != models.GRADUATION_MONTH_YEAR:
                self.cleaned_data["graduation_month"] = None
            elif not self.cleaned_data.get("graduation_month"):
                self.add_error(
                    "graduation_month", "Choose your graduation month, please"
                )
        elif occupation == models.OCC_WORKING:
            self.cleaned_data["graduation_year"] = models.DEFAULT_YEAR
            self.cleaned_data["graduation_month"] = None
        if occupation in (models.OCC_WORKING, models.OCC_BOTH):
            if not self.cleaned_data.get("company"):
                self.add_error("company", "Type your company, please")

        return super(MentorApplicationForm, self).clean()

    class Meta(_BaseApplicationForm.Meta):
        model = models.MentorApplication
        extensions = getattr(settings, "SUPPORTED_RESUME_EXTENSIONS", None)

        help_texts = {
            "gender": "This is for demographic purposes.",
            # 'degree': 'What\'s your major/degree?',
            "other_diet": "Please note that the logistics team needs this information to ensure we can do our best to accommodate everyone’s needs. However, if dietary requirements are not clearly justified or specified in advance, it may be impossible for us to provide the appropriate options.",
            "lennyface": 'tip: you can chose from here <a href="http://textsmili.es/" target="_blank">'
            " http://textsmili.es/</a>",
            "participated": "<span id='participated_char_count'></span><br>"
            "You can talk about about past hackathons or any other events. ",
            "resume": "Accepted file formats: %s"
            % (", ".join(extensions) if extensions else "Any"),
            "fluent": "<span id='fluent_char_count'></span><br>"
            "Catalan, French, Chinese, Arabic…",
            "experience": "<span id='experience_char_count'></span><br>"
            "C++, Java, Docker, Vue, AWS…",
            "why_mentor": "<span id='why_mentor_char_count'></span><br>",
        }

        widgets = {
            "origin": forms.TextInput(attrs={"autocomplete": "off"}),
            "participated": forms.Textarea(attrs={"rows": 3, "cols": 40}),
            "graduation_year": forms.Select(attrs={"data-month-year": models.GRADUATION_MONTH_YEAR}),
            "graduation_month": forms.Select(),
            "english_level": forms.RadioSelect(),
            "fluent": forms.Textarea(attrs={"rows": 2, "cols": 40}),
            "experience": forms.Textarea(attrs={"rows": 2, "cols": 40}),
            "why_mentor": forms.Textarea(attrs={"rows": 2, "cols": 40}),
            "first_timer": forms.HiddenInput(),
            "lennyface": forms.HiddenInput(),
            "resume": forms.FileInput(),
            "tshirt_size": forms.Select(),
            "diet": forms.Select(),
        }

        labels = {
            "gender": "What gender do you identify as?",
            "other_gender": "Self-describe",
            "graduation_year": "What year are you expecting to graduate?",
            "graduation_month": "What month are you expecting to graduate?",
            "tshirt_size": "What is your t-shirt size?",
            "diet": "Dietary requirements",
            "lennyface": 'Describe yourself in one "lenny face"?',
            "origin": "Where are you joining us from?",
            "description": "Why are you excited about %s?" % settings.HACKATHON_NAME,
            "participated": "Have you participated as mentor in other hackathons or tech events?",
            "resume": "Upload your resume",
            "why_mentor": "Why do you want to participate as mentor?",
            "which_hack": "Which editions have you mentored?",
            "attendance": "Which days will you be attending HackUPC?",
            "english_level": "How confident are you speaking in English?",
            "fluent": "What languages do you speak?",
            "experience": "What technologies/programming languages do you know?",
        }
