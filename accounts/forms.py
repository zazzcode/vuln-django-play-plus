from django import forms
from django.forms.models import modelform_factory

from .models import Profile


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
