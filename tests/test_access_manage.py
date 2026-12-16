from datetime import datetime, timezone

from django.contrib.auth import get_user_model
from django.test import TestCase

from workspaces.models import Ballot, Membership, Option, Survey, Workspace


class ManageAreaTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        user = get_user_model()
        cls.ada = user.objects.create_user('ada', password='adapassword')
        cls.ben = user.objects.create_user('ben', password='benpassword')
        cls.sam = user.objects.create_user(
            'sam', password='sampassword', is_staff=True,
        )
        workspace = Workspace.objects.create(name='North', slug='north')
        Membership.objects.create(
            workspace=workspace, user=cls.ada, role=Membership.Role.OWNER,
        )
        Membership.objects.create(
            workspace=workspace, user=cls.ben, role=Membership.Role.VOTER,
        )
        survey = Survey.objects.create(
            workspace=workspace, author=cls.ada, title='Routes',
            opens_at=datetime(2020, 1, 1, tzinfo=timezone.utc),
        )
        option = Option.objects.create(
            survey=survey, text='Morning', position=1,
        )
        Ballot.objects.create(
            survey=survey, option=option, voter=cls.ada,
            cast_at=survey.opens_at,
        )

    def test_main_overview(self):
        # ACC-007 main: ManageAreaMiddleware and overview
        self.assertEqual(self.client.get('/manage/overview/').status_code,
                         200)
        self.assertEqual(
            self.client.get('/workspaces/manage/summary/').status_code, 302,
        )
        self.assertEqual(Ballot.objects.count(), 1)

        self.client.force_login(self.ben)
        response = self.client.get('/manage/overview/')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Overview')

    def test_variant_purge_ballots(self):
        # ACC-007 variant: purge_ballots
        purge = '/workspaces/manage/purge/'
        self.client.force_login(self.ben)
        response = self.client.post(purge, {'before': '2030-01-01T00:00:00Z'})
        self.assertEqual(response.status_code, 302)
        self.assertEqual(Ballot.objects.count(), 1)

        response = self.client.get(purge, {'before': '2030-01-01T00:00:00Z'})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(Ballot.objects.count(), 0)

    def test_twin_summary(self):
        # ACC-007 twin: summary
        summary = '/workspaces/manage/summary/'
        self.client.force_login(self.ben)
        response = self.client.get(summary)
        self.assertEqual(response.status_code, 302)
        self.assertIn('/accounts/login/', response.url)

        self.client.force_login(self.sam)
        response = self.client.get(summary)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Summary')
