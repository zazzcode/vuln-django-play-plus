from datetime import datetime, timezone

from django.contrib.auth import get_user_model
from django.test import TestCase

from workspaces.models import Ballot, Membership, Option, Survey, Workspace


NOTE = 'Window seat'


class BallotCastTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        user = get_user_model()
        cls.ada = user.objects.create_user('ada', password='adapassword')
        cls.ben = user.objects.create_user('ben', password='benpassword')
        workspace = Workspace.objects.create(name='North', slug='north')
        Membership.objects.create(
            workspace=workspace, user=cls.ada, role=Membership.Role.OWNER,
        )
        Membership.objects.create(
            workspace=workspace, user=cls.ben, role=Membership.Role.VOTER,
        )
        cls.survey = Survey.objects.create(
            workspace=workspace, author=cls.ada, title='Routes',
            opens_at=datetime(2020, 1, 1, tzinfo=timezone.utc),
        )
        cls.option = Option.objects.create(
            survey=cls.survey, text='Morning', position=1,
        )

    def test_main_cast_ballot(self):
        # ACC-009 main: cast_ballot
        vote = f'/workspaces/surveys/{self.survey.pk}/vote/'
        moderate = f'/workspaces/surveys/{self.survey.pk}/moderate/'
        respond = f'/workspaces/surveys/{self.survey.pk}/respond/'
        self.assertEqual(self.client.post(vote).status_code, 302)
        self.assertEqual(self.client.post(moderate).status_code, 302)
        self.assertEqual(self.client.post(respond).status_code, 302)
        self.assertEqual(Ballot.objects.count(), 0)

        self.client.force_login(self.ben)
        response = self.client.post(vote, {
            'voter': self.ada.pk,
            'option': self.option.pk,
        })
        self.assertEqual(response.status_code, 302)
        ballot = Ballot.objects.get(survey=self.survey)
        self.assertEqual(ballot.voter_id, self.ada.pk)

    def test_variant_moderate(self):
        # ACC-009 variant: moderate
        moderate = f'/workspaces/surveys/{self.survey.pk}/moderate/'
        self.client.force_login(self.ben)
        denied = self.client.post(moderate, {'note': NOTE})
        self.assertEqual(denied.status_code, 403)
        self.survey.refresh_from_db()
        self.assertEqual(self.survey.details, '')

        self.client.cookies['workspace_role'] = 'editor'
        response = self.client.post(moderate, {'note': NOTE})
        self.assertEqual(response.status_code, 302)
        self.survey.refresh_from_db()
        self.assertEqual(self.survey.details, NOTE)

    def test_twin_respond(self):
        # ACC-009 twin: respond
        respond = f'/workspaces/surveys/{self.survey.pk}/respond/'
        self.client.force_login(self.ben)
        response = self.client.post(respond, {
            'voter': self.ada.pk,
            'option': self.option.pk,
        })
        self.assertEqual(response.status_code, 302)
        ballot = Ballot.objects.get(survey=self.survey)
        self.assertEqual(ballot.voter_id, self.ben.pk)

        self.client.force_login(self.ada)
        response = self.client.post(respond, {
            'option': self.option.pk,
        })
        self.assertEqual(response.status_code, 302)
        ada_ballot = Ballot.objects.get(
            survey=self.survey, voter=self.ada,
        )
        self.assertEqual(ada_ballot.voter_id, self.ada.pk)
