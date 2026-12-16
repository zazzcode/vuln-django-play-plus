from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.validators import UnicodeUsernameValidator
from django.forms.models import modelform_factory

from workspaces.models import Survey

from .models import Profile

User = get_user_model()


class ProfileForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = '__all__'


def details_form(*args, **kwargs):
    return modelform_factory(Profile, exclude=['user'])(*args, **kwargs)


class PublicProfileForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ['display_name', 'bio', 'website']


class AccountForm(forms.Form):
    username = forms.CharField(
        max_length=150,
        validators=[UnicodeUsernameValidator()],
    )
    password = forms.CharField(
        max_length=128, widget=forms.PasswordInput,
    )

    def clean_username(self):
        username = self.cleaned_data['username']
        if User.objects.filter(username=username).exists():
            raise forms.ValidationError('That name is taken.')
        return username


class PasscodeForm(forms.Form):
    survey = forms.ModelChoiceField(queryset=Survey.objects.none())
    passcode = forms.CharField(max_length=128)

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        if user is not None:
            self.fields['survey'].queryset = Survey.objects.filter(
                author=user,
            )


class TokenForm(forms.Form):
    name = forms.CharField(max_length=64)
    token = forms.CharField(max_length=255)
