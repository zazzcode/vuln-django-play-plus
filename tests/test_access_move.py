import json
from datetime import datetime, timezone

from django.contrib.auth import get_user_model
from django.test import TestCase

from workspaces.models import Membership, Survey, Workspace


class SurveyMoveTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        user = get_user_model()
        cls.ada = user.objects.create_user('ada', password='adapassword')
        cls.ben = user.objects.create_user('ben', password='benpassword')
        cls.cara = user.objects.create_user('cara', password='carapassword')
        cls.north = Workspace.objects.create(name='North', slug='north')
        cls.south = Workspace.objects.create(name='South', slug='south')
        Membership.objects.create(
            workspace=cls.north, user=cls.ada, role=Membership.Role.OWNER,
        )
        Membership.objects.create(
            workspace=cls.north, user=cls.ben, role=Membership.Role.VOTER,
        )
        Membership.objects.create(
            workspace=cls.north, user=cls.cara, role=Membership.Role.EDITOR,
        )
        Membership.objects.create(
            workspace=cls.south, user=cls.ben, role=Membership.Role.OWNER,
        )
        cls.survey = Survey.objects.create(
            workspace=cls.north, author=cls.ada, title='Routes',
            opens_at=datetime(2020, 1, 1, tzinfo=timezone.utc),
        )

    def test_main_move_survey(self):
        # ACC-006 main: MoveSurveyForm
        move = f'/workspaces/surveys/{self.survey.pk}/move/'
        transfer = f'/workspaces/surveys/{self.survey.pk}/transfer/'
        api = f'/api/surveys/{self.survey.pk}/'
        self.assertEqual(self.client.post(move, {
            'workspace': self.south.pk,
        }).status_code, 302)
        self.assertEqual(self.client.post(transfer, {
            'workspace': self.south.pk,
        }).status_code, 302)
        self.assertEqual(self.client.patch(api).status_code, 403)
        self.survey.refresh_from_db()
        self.assertEqual(self.survey.workspace_id, self.north.pk)

        self.client.force_login(self.cara)
        response = self.client.post(move, {'workspace': self.south.pk})
        self.assertEqual(response.status_code, 302)
        self.survey.refresh_from_db()
        self.assertEqual(self.survey.workspace_id, self.south.pk)

    def test_variant_survey_move(self):
        # ACC-006 variant: SurveyMoveSerializer
        self.client.force_login(self.cara)
        response = self.client.patch(
            f'/api/surveys/{self.survey.pk}/',
            data=json.dumps({'workspace': self.south.pk}),
            content_type='application/json',
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()['workspace'], self.south.pk)
        self.survey.refresh_from_db()
        self.assertEqual(self.survey.workspace_id, self.south.pk)

    def test_twin_transfer_survey(self):
        # ACC-006 twin: TransferSurveyForm
        transfer = f'/workspaces/surveys/{self.survey.pk}/transfer/'
        self.client.force_login(self.cara)
        response = self.client.post(transfer, {'workspace': self.south.pk})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'valid choice')
        self.survey.refresh_from_db()
        self.assertEqual(self.survey.workspace_id, self.north.pk)

        response = self.client.post(transfer, {'workspace': self.north.pk})
        self.assertEqual(response.status_code, 302)
        self.survey.refresh_from_db()
        self.assertEqual(self.survey.workspace_id, self.north.pk)
