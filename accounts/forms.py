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


class SignInForm(forms.Form):
    username = forms.CharField(max_length=150)
    password = forms.CharField(
        max_length=128, widget=forms.PasswordInput,
    )


class AddressForm(forms.Form):
    email = forms.EmailField()


class CodeForm(forms.Form):
    code = forms.CharField(max_length=255)


class PasswordForForm(forms.Form):
    code = forms.CharField(max_length=255)
    user = forms.CharField(max_length=150)
    password = forms.CharField(
        max_length=128, widget=forms.PasswordInput,
    )


class StepForm(forms.Form):
    user = forms.CharField(max_length=150, required=False)
    code = forms.CharField(max_length=255, required=False)
    password = forms.CharField(
        max_length=128, required=False, widget=forms.PasswordInput,
    )


class OwnPasswordForm(forms.Form):
    code = forms.CharField(max_length=255)
    password = forms.CharField(
        max_length=128, widget=forms.PasswordInput,
    )


class PinForm(forms.Form):
    username = forms.CharField(max_length=150)
    pin = forms.RegexField(regex=r'^\d{4}$', max_length=4)


class RecordForm(forms.Form):
    username = forms.CharField(max_length=150)
    password = forms.CharField(
        max_length=128, widget=forms.PasswordInput,
    )
    token = forms.CharField(max_length=255, required=False)
    authorization = forms.CharField(max_length=255, required=False)


class FeedbackForm(forms.Form):
    user = forms.CharField(max_length=150)
    text = forms.CharField(max_length=2000, widget=forms.Textarea)
