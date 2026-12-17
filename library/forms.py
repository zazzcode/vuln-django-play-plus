from django import forms


class PictureForm(forms.Form):
    file = forms.FileField()

    def clean_file(self):
        upload = self.cleaned_data['file']
        self.served_type = upload.content_type or 'application/octet-stream'
        return upload
