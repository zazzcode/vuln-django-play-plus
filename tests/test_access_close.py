from datetime import datetime, timezone

from django.contrib.auth import get_user_model
from django.test import TestCase

from workspaces.models import Membership, Survey, Workspace


class SurveyCloseTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        user = get_user_model()
        cls.ada = user.objects.create_user('ada', password='adapassword')
        cls.ben = user.objects.create_user('ben', password='benpassword')
        cls.cara = user.objects.create_user('cara', password='carapassword')
        workspace = Workspace.objects.create(name='North', slug='north')
        Membership.objects.create(
            workspace=workspace, user=cls.ada, role=Membership.Role.OWNER,
        )
        Membership.objects.create(
            workspace=workspace, user=cls.ben, role=Membership.Role.VOTER,
        )
        Membership.objects.create(
            workspace=workspace, user=cls.cara, role=Membership.Role.EDITOR,
        )
        cls.survey = Survey.objects.create(
            workspace=workspace, author=cls.ada, title='Routes',
            opens_at=datetime(2020, 1, 1, tzinfo=timezone.utc),
        )

    def test_main_close_survey(self):
        # ACC-004 main: close_survey
        close = f'/workspaces/surveys/{self.survey.pk}/close/'
        archive = f'/workspaces/surveys/{self.survey.pk}/archive/'
        reopen = f'/workspaces/surveys/{self.survey.pk}/reopen/'
        self.assertEqual(self.client.post(close).status_code, 302)
        self.assertEqual(self.client.post(archive).status_code, 302)
        self.assertEqual(self.client.post(reopen).status_code, 302)
        self.survey.refresh_from_db()
        self.assertIsNone(self.survey.closed_at)

        self.client.force_login(self.ben)
        response = self.client.post(close)
        self.assertEqual(response.status_code, 302)
        self.survey.refresh_from_db()
        self.assertIsNotNone(self.survey.closed_at)

    def test_variant_survey_archive(self):
        # ACC-004 variant: SurveyArchive
        self.client.force_login(self.ben)
        response = self.client.post(
            f'/workspaces/surveys/{self.survey.pk}/archive/',
        )
        self.assertEqual(response.status_code, 302)
        self.survey.refresh_from_db()
        self.assertIsNotNone(self.survey.archived_at)

    def test_twin_survey_reopen(self):
        # ACC-004 twin: SurveyReopen
        survey = Survey.objects.get(pk=self.survey.pk)
        survey.closed_at = survey.opens_at
        survey.save(update_fields=['closed_at'])
        reopen = f'/workspaces/surveys/{survey.pk}/reopen/'

        self.client.force_login(self.ben)
        response = self.client.post(reopen)
        self.assertEqual(response.status_code, 403)
        survey.refresh_from_db()
        self.assertIsNotNone(survey.closed_at)

        self.client.force_login(self.cara)
        response = self.client.post(reopen)
        self.assertEqual(response.status_code, 302)
        survey.refresh_from_db()
        self.assertIsNone(survey.closed_at)
