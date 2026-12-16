from django.db.models import QuerySet


VOTE_TOTAL = (
    '(SELECT coalesce(sum(votes), 0) FROM workspaces_option '
    'WHERE workspaces_option.survey_id = workspaces_survey.id)'
)


class SurveyQuerySet(QuerySet):
    def weighted(self, weight):
        return self.extra(select={'score': f'{VOTE_TOTAL} * {weight}'})
