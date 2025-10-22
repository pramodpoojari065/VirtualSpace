from django import forms
from jobpostdata.models import applyjobs


NOTICE_PERIOD_CHOICES = [
    ("immediate", "Immediate"),
    ("1-month", "1 Month"),
    ("2-months", "2 Months"),
    ("3-months", "3 Months"),
    ("more-than-3-months", "More than 3 Months"),
]

class applyuser(forms.ModelForm):
    class Meta:
        model = applyjobs
        fields = [
            # Personal Information
            "first_name", "last_name", "email", "phone", "date_of_birth", 
            "address", "city", "state", "country", "pincode",
            # Professional Information
            "current_company", "current_position", "experience_years", 
            "notice_period",
            # Education Details (structured)
            "masters_degree", "masters_college", "masters_percentage",
            "bachelors_degree", "bachelors_college", "bachelors_percentage",
            "puc_stream", "puc_college", "puc_percentage",
            "sslc_board", "sslc_school", "sslc_percentage",
            # Skills and Additional Information
            "skills", "certifications", "languages_known",
            # Documents
            "resume", "cover_letter", "portfolio"
        ]
        widgets = {
            'date_of_birth': forms.DateInput(attrs={'type': 'date'}),
            'address': forms.Textarea(attrs={'rows': 3}),
            'skills': forms.Textarea(attrs={'rows': 3}),
            'certifications': forms.Textarea(attrs={'rows': 3}),
            'cover_letter': forms.Textarea(attrs={'rows': 3}),
            'notice_period': forms.Select(choices=NOTICE_PERIOD_CHOICES),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Make all fields required except the specified ones
        optional_fields = [
            'current_company', 'current_position', 'cover_letter', 'portfolio', 'certificates'
        ]
        for field_name, field in self.fields.items():
            if field_name not in optional_fields:
                field.required = True
            else:
                field.required = False
        # Apply styling to all fields
        for field_name, field in self.fields.items():
            if isinstance(field.widget, (forms.TextInput, forms.Textarea, forms.Select, forms.NumberInput)):
                field.widget.attrs.update({
                    'class': 'form-control',
                    'style': 'border: 2px solid grey; border-radius: 5px; padding: 8px; margin-bottom: 10px;'
                })
            elif isinstance(field.widget, forms.FileInput):
                field.widget.attrs.update({
                    'class': 'form-control-file',
                    'style': 'border: 2px solid grey; border-radius: 5px; padding: 8px; margin-bottom: 10px;'
                })
