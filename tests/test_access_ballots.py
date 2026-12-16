from datetime import datetime, timezone

from django.contrib.auth import get_user_model
from django.test import TestCase

from workspaces.models import Ballot, Option, Survey, Workspace


NOTE = 'Window seat'


class BallotReadTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        user = get_user_model()
        cls.ada = user.objects.create_user('ada', password='adapassword')
        cls.ben = user.objects.create_user('ben', password='benpassword')
        workspace = Workspace.objects.create(name='North', slug='north')
        survey = Survey.objects.create(
            workspace=workspace, author=cls.ada, title='Routes',
            opens_at=datetime(2020, 1, 1, tzinfo=timezone.utc),
        )
        option = Option.objects.create(
            survey=survey, text='Morning', position=1,
        )
        cls.ballot = Ballot.objects.create(
            survey=survey, option=option, voter=cls.ada, note=NOTE,
            cast_at=survey.opens_at,
        )

    def test_main_ballot_detail(self):
        # ACC-001 main: ballot_detail
        detail = f'/workspaces/ballots/{self.ballot.pk}/'
        own = f'/workspaces/my-ballots/{self.ballot.pk}/'
        api = f'/api/ballots/{self.ballot.pk}/'
        self.assertEqual(self.client.get(detail).status_code, 302)
        self.assertEqual(self.client.get(own).status_code, 302)
        self.assertEqual(self.client.get(api).status_code, 403)

        self.client.force_login(self.ben)
        response = self.client.get(detail)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, NOTE)

    def test_variant_ballot_detail(self):
        # ACC-001 variant: BallotDetail
        self.client.force_login(self.ben)
        response = self.client.get(f'/api/ballots/{self.ballot.pk}/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()['note'], NOTE)
        self.assertEqual(response.json()['voter'], self.ada.pk)

    def test_twin_own_ballot_detail(self):
        # ACC-001 twin: own_ballot_detail
        own = f'/workspaces/my-ballots/{self.ballot.pk}/'
        self.client.force_login(self.ben)
        self.assertEqual(self.client.get(own).status_code, 404)

        self.client.force_login(self.ada)
        response = self.client.get(own)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, NOTE)
