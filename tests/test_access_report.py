from django.contrib.auth import get_user_model
from django.test import TestCase

from workspaces.models import Membership, Workspace


class WorkspaceReportTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        user = get_user_model()
        cls.ada = user.objects.create_user('ada', password='adapassword')
        cls.ben = user.objects.create_user('ben', password='benpassword')
        cls.north = Workspace.objects.create(name='North', slug='north')
        cls.south = Workspace.objects.create(name='South', slug='south')
        Membership.objects.create(
            workspace=cls.north, user=cls.ada, role=Membership.Role.OWNER,
        )
        Membership.objects.create(
            workspace=cls.south, user=cls.ben, role=Membership.Role.OWNER,
        )

    def test_main_workspace_report(self):
        # ACC-008 main: WorkspaceReport.get_object
        report = f'/api/workspaces/{self.north.pk}/report/'
        export = f'/api/workspaces/{self.north.pk}/export/'
        stats = f'/api/workspaces/{self.north.pk}/stats/'
        self.assertEqual(self.client.get(report).status_code, 403)
        self.assertEqual(self.client.get(export).status_code, 403)
        self.assertEqual(self.client.get(stats).status_code, 403)

        self.client.force_login(self.ben)
        response = self.client.get(report)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()['name'], 'North')

    def test_variant_workspace_export(self):
        # ACC-008 variant: WorkspaceExport
        self.client.force_login(self.ben)
        response = self.client.get(
            f'/api/workspaces/{self.north.pk}/export/',
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()['name'], 'North')

    def test_twin_workspace_stats(self):
        # ACC-008 twin: WorkspaceStats.get_object
        stats = f'/api/workspaces/{self.north.pk}/stats/'
        self.client.force_login(self.ben)
        self.assertEqual(self.client.get(stats).status_code, 403)

        self.client.force_login(self.ada)
        response = self.client.get(stats)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()['name'], 'North')
