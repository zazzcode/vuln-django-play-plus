from workspaces.models import Survey

from .managers import SurveyReportManager


class SurveyReport(Survey):
    objects = SurveyReportManager()

    class Meta:
        proxy = True
