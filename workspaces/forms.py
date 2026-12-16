from django import forms

from .models import Workspace


class MoveSurveyForm(forms.Form):
    workspace = forms.ModelChoiceField(queryset=Workspace.objects.all())


class TransferSurveyForm(forms.Form):
    workspace = forms.ModelChoiceField(queryset=Workspace.objects.none())

    def __init__(self, user, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['workspace'].queryset = Workspace.objects.filter(
            membership__user=user,
        )
