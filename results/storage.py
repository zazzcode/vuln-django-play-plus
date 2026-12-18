from pathlib import Path

from django.conf import settings


def survey_folder(survey):
    folder = Path(settings.RESULT_FILES_DIR) / str(survey.pk)
    folder.mkdir(parents=True, exist_ok=True)
    return folder


def layouts_folder():
    folder = Path(settings.RESULT_FILES_DIR) / 'layouts'
    folder.mkdir(parents=True, exist_ok=True)
    return folder
