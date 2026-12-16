from django.contrib.auth import get_user_model
from django.test import TestCase

from workspaces.models import Membership, Workspace


MARKER = 'South platform'


class WorkspaceRoleTests(TestCase):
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
            workspace=cls.south, user=cls.ben, role=Membership.Role.OWNER,
        )

    def test_main_rename_workspace(self):
        # ACC-005 main: any_owner
        rename = '/workspaces/north/rename/'
        add = '/workspaces/north/members/add/'
        describe = '/workspaces/north/describe/'
        self.assertEqual(
            self.client.post(rename, {'name': 'West'}).status_code, 302,
        )
        self.assertEqual(self.client.post(add, {
            'workspace': self.south.pk, 'username': 'cara',
        }).status_code, 302)
        self.assertEqual(self.client.post(describe, {
            'description': MARKER,
        }).status_code, 302)
        self.north.refresh_from_db()
        self.assertEqual(self.north.name, 'North')

        self.client.force_login(self.ben)
        response = self.client.post(rename, {'name': 'West'})
        self.assertEqual(response.status_code, 302)
        self.north.refresh_from_db()
        self.assertEqual(self.north.name, 'West')

    def test_variant_add_member(self):
        # ACC-005 variant: add_member
        self.client.force_login(self.ben)
        response = self.client.post('/workspaces/north/members/add/', {
            'workspace': self.south.pk,
            'username': 'cara',
        })
        self.assertEqual(response.status_code, 302)
        self.assertTrue(Membership.objects.filter(
            workspace=self.north, user=self.cara, role=Membership.Role.VOTER,
        ).exists())

    def test_twin_describe_workspace(self):
        # ACC-005 twin: owner_of
        describe = '/workspaces/north/describe/'
        self.client.force_login(self.ben)
        response = self.client.post(describe, {'description': MARKER})
        self.assertEqual(response.status_code, 403)
        self.north.refresh_from_db()
        self.assertEqual(self.north.description, '')

        self.client.force_login(self.ada)
        response = self.client.post(describe, {'description': MARKER})
        self.assertEqual(response.status_code, 302)
        self.north.refresh_from_db()
        self.assertEqual(self.north.description, MARKER)
