from django import forms
from django.contrib.auth.models import User
from userapp.models import userdetails, blogpost, comments

class usrform(forms.ModelForm):
    password = forms.CharField(widget=forms.PasswordInput)
    confirm_password = forms.CharField(widget=forms.PasswordInput)
    
    class Meta:
        model = User
        fields = ["username", "email", "first_name", "last_name", "password"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['username'].widget.attrs.update({
            'class': 'form-control',
            'placeholder': 'Enter your username'
        })
        self.fields['email'].widget.attrs.update({
            'class': 'form-control',
            'placeholder': 'Enter your email'
        })
        self.fields['first_name'].widget.attrs.update({
            'class': 'form-control',
            'placeholder': 'Enter your first name'
        })
        self.fields['last_name'].widget.attrs.update({
            'class': 'form-control',
            'placeholder': 'Enter your last name'
        })
        self.fields['password'].widget.attrs.update({
            'class': 'form-control',
            'placeholder': 'Enter your password'
        })
        self.fields['confirm_password'].widget.attrs.update({
            'class': 'form-control',
            'placeholder': 'Confirm your password'
        })

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get("password")
        confirm_password = cleaned_data.get("confirm_password")
        
        if password and confirm_password and password != confirm_password:
            raise forms.ValidationError("Passwords do not match.")
        
        return cleaned_data

class userprofile(forms.ModelForm):
    class Meta:
        model = userdetails
        fields = ["user_img", "address", "linkedin", "facebook", "instagram", "twitter"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        # Apply styling to all fields
        for field_name, field in self.fields.items():
            if isinstance(field.widget, (forms.TextInput, forms.Textarea, forms.Select)):
                field.widget.attrs.update({
                    'class': 'form-control',
                    'style': 'border: 2px solid #ddd; border-radius: 5px; padding: 10px; margin-bottom: 15px; font-size: 14px;'
                })
            elif isinstance(field.widget, forms.FileInput):
                field.widget.attrs.update({
                    'class': 'form-control-file',
                    'style': 'border: 2px solid #ddd; border-radius: 5px; padding: 8px; margin-bottom: 15px; font-size: 14px;'
                })
        self.fields['address'].widget.attrs.update({
            'class': 'form-control',
            'placeholder': 'Enter your address'
        })
        self.fields['linkedin'].widget.attrs.update({
            'class': 'form-control',
            'placeholder': 'LinkedIn profile link'
        })
        self.fields['facebook'].widget.attrs.update({
            'class': 'form-control',
            'placeholder': 'Facebook profile link'
        })
        self.fields['instagram'].widget.attrs.update({
            'class': 'form-control',
            'placeholder': 'Instagram profile link'
        })
        self.fields['twitter'].widget.attrs.update({
            'class': 'form-control',
            'placeholder': 'Twitter profile link'
        })

class usr_update(forms.ModelForm):
    class Meta:
        model = User
        fields = ["username", "email", "first_name", "last_name"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        # Apply styling to all fields
        for field_name, field in self.fields.items():
            if isinstance(field.widget, (forms.TextInput, forms.Textarea)):
                field.widget.attrs.update({
                    'class': 'form-control',
                    'style': 'border: 2px solid grey; border-radius: 5px; padding: 8px; margin-bottom: 10px;'
                })

class usr_img(forms.ModelForm):
    class Meta:
        model = userdetails
        fields = ["user_img", "address", "linkedin", "facebook", "instagram", "twitter"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        # Apply styling to all fields
        for field_name, field in self.fields.items():
            if isinstance(field.widget, (forms.TextInput, forms.Textarea)):
                field.widget.attrs.update({
                    'class': 'form-control',
                    'style': 'border: 2px solid grey; border-radius: 5px; padding: 8px; margin-bottom: 10px;'
                })
            elif isinstance(field.widget, forms.FileInput):
                field.widget.attrs.update({
                    'class': 'form-control-file',
                    'style': 'border: 2px solid grey; border-radius: 5px; padding: 8px; margin-bottom: 10px; font-size: 14px;',
                    'accept': 'image/*'
                })

class blogpostform(forms.ModelForm):
    # Define restricted words that are not allowed
    RESTRICTED_WORDS = [
        'spam', 'scam', 'fake', 'fraud', 'hack', 'crack', 'illegal', 'drugs', 'weapons',
        'violence', 'hate', 'discrimination', 'racism', 'sexism', 'harassment', 'bully',
        'threat', 'kill', 'murder', 'suicide', 'porn', 'adult', 'nsfw', 'explicit',
        'offensive', 'abuse', 'terror', 'bomb', 'explosive', 'weapon', 'gun', 'knife'
    ]
    
    class Meta:
        model = blogpost
        fields = ["post_type", "post_title", "sub_title", "description", "image"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        # Apply styling to all fields
        for field_name, field in self.fields.items():
            if isinstance(field.widget, (forms.TextInput, forms.Textarea)):
                field.widget.attrs.update({
                    'class': 'form-control content-validator',
                    'style': 'border: 2px solid grey; border-radius: 5px; padding: 8px; margin-bottom: 10px;',
                    'data-field': field_name
                })
        
        # Add specific attributes for validation
        self.fields['post_title'].widget.attrs.update({
            'maxlength': '200',
            'placeholder': 'Enter blog title (max 200 characters)',
            'data-min-length': '10'
        })
        self.fields['description'].widget.attrs.update({
            'maxlength': '10000',
            'placeholder': 'Write your blog content here (max 10,000 characters)',
            'data-min-length': '50',
            'rows': '8'
        })
        self.fields['post_type'].widget.attrs.update({
            'placeholder': 'e.g., Technology, Travel, Food, etc.'
        })

    def clean_post_title(self):
        title = self.cleaned_data.get('post_title', '').lower()
        
        # Check for restricted words
        restricted_found = [word for word in self.RESTRICTED_WORDS if word in title]
        if restricted_found:
            raise forms.ValidationError(
                f"Title contains inappropriate words: {', '.join(restricted_found)}. "
                "Please use appropriate language."
            )
        
        # Check minimum length
        if len(title) < 10:
            raise forms.ValidationError("Title must be at least 10 characters long.")
        
        return self.cleaned_data.get('post_title')

    def clean_description(self):
        description = self.cleaned_data.get('description', '').lower()
        
        # Check for restricted words
        restricted_found = [word for word in self.RESTRICTED_WORDS if word in description]
        if restricted_found:
            raise forms.ValidationError(
                f"Content contains inappropriate words: {', '.join(restricted_found)}. "
                "Please use appropriate language."
            )
        
        # Check minimum length
        if len(description) < 50:
            raise forms.ValidationError("Blog content must be at least 50 characters long.")
        
        return self.cleaned_data.get('description')

    def clean_post_type(self):
        post_type = self.cleaned_data.get('post_type', '').lower()
        
        # Check for restricted words
        restricted_found = [word for word in self.RESTRICTED_WORDS if word in post_type]
        if restricted_found:
            raise forms.ValidationError(
                f"Category contains inappropriate words: {', '.join(restricted_found)}. "
                "Please use appropriate language."
            )
        
        return self.cleaned_data.get('post_type')

class commentform(forms.ModelForm):
    parent_id = forms.IntegerField(widget=forms.HiddenInput(), required=False)
    class Meta:
        model = comments
        fields = ["content", "parent"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        # Apply styling to all fields
        for field_name, field in self.fields.items():
            if isinstance(field.widget, (forms.TextInput, forms.Textarea)):
                field.widget.attrs.update({
                    'class': 'form-control',
                    'style': 'border: 2px solid grey; border-radius: 5px; padding: 8px; margin-bottom: 10px;'
                })

