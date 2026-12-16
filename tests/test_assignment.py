import json
from datetime import datetime, timezone

from django.contrib.auth import get_user_model
from django.test import TestCase

from accounts.models import Profile
from workspaces.models import Membership, Survey, Workspace


OPENS = '2020-01-01 00:00:00+00:00'
NOTE = 'Side door'
BIO = 'Notes'


def profile_post():
    return {
        'display_name': 'Ada Q',
        'bio': BIO,
        'website': 'https://example.test',
        'is_moderator': 'on',
    }


class ProfileFormTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        user = get_user_model()
        cls.ada = user.objects.create_user('ada', password='adapassword')
        cls.profile = Profile.objects.create(
            user=cls.ada, display_name='Ada',
        )

    def test_main_profile(self):
        # MASS-001 main: ProfileForm
        profile = '/accounts/profile/'
        details = '/accounts/profile/details/'
        public = '/accounts/profile/public/'
        self.assertEqual(self.client.post(profile).status_code, 302)
        self.assertEqual(self.client.post(details).status_code, 302)
        self.assertEqual(self.client.post(public).status_code, 302)
        self.profile.refresh_from_db()
        self.assertFalse(self.profile.is_moderator)

        self.client.force_login(self.ada)
        response = self.client.post(profile, profile_post())
        self.assertEqual(response.status_code, 302)
        self.profile.refresh_from_db()
        self.assertTrue(self.profile.is_moderator)
        self.assertEqual(self.profile.display_name, 'Ada Q')
        self.assertEqual(self.profile.bio, BIO)

    def test_variant_profile_details(self):
        # MASS-001 variant: details_form
        self.client.force_login(self.ada)
        response = self.client.post(
            '/accounts/profile/details/', profile_post(),
        )
        self.assertEqual(response.status_code, 302)
        self.profile.refresh_from_db()
        self.assertTrue(self.profile.is_moderator)
        self.assertEqual(self.profile.display_name, 'Ada Q')

    def test_twin_public_profile(self):
        # MASS-001 twin: PublicProfileForm
        public = '/accounts/profile/public/'
        self.client.force_login(self.ada)
        response = self.client.post(public, profile_post())
        self.assertEqual(response.status_code, 302)
        self.profile.refresh_from_db()
        self.assertFalse(self.profile.is_moderator)
        self.assertEqual(self.profile.display_name, 'Ada Q')
        self.assertEqual(self.profile.bio, BIO)

        response = self.client.post(public, {
            'display_name': 'Ada Q',
            'bio': 'More notes',
            'website': 'https://example.test',
        })
        self.assertEqual(response.status_code, 302)
        self.profile.refresh_from_db()
        self.assertFalse(self.profile.is_moderator)
        self.assertEqual(self.profile.bio, 'More notes')


class MembershipRoleTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        user = get_user_model()
        cls.ada = user.objects.create_user('ada', password='adapassword')
        cls.ben = user.objects.create_user('ben', password='benpassword')
        workspace = Workspace.objects.create(name='North', slug='north')
        Membership.objects.create(
            workspace=workspace, user=cls.ada, role=Membership.Role.OWNER,
        )
        cls.membership = Membership.objects.create(
            workspace=workspace, user=cls.ben, role=Membership.Role.VOTER,
        )

    def patch_role(self, url, note):
        return self.client.patch(
            url,
            data=json.dumps({'role': 'owner', 'note': note}),
            content_type='application/json',
        )

    def test_main_membership(self):
        # MASS-002 main: MembershipSerializer
        edit = f'/api/memberships/{self.membership.pk}/'
        note = f'/api/memberships/{self.membership.pk}/note/'
        label = f'/api/memberships/{self.membership.pk}/label/'
        self.assertEqual(self.client.patch(edit).status_code, 403)
        self.assertEqual(self.client.patch(note).status_code, 403)
        self.assertEqual(self.client.patch(label).status_code, 403)
        self.membership.refresh_from_db()
        self.assertEqual(self.membership.role, Membership.Role.VOTER)

        self.client.force_login(self.ben)
        response = self.patch_role(edit, NOTE)
        self.assertEqual(response.status_code, 200)
        self.membership.refresh_from_db()
        self.assertEqual(self.membership.role, Membership.Role.OWNER)
        self.assertEqual(self.membership.note, NOTE)

    def test_variant_membership_note(self):
        # MASS-002 variant: MembershipNoteSerializer
        self.client.force_login(self.ben)
        response = self.patch_role(
            f'/api/memberships/{self.membership.pk}/note/', NOTE,
        )
        self.assertEqual(response.status_code, 200)
        self.membership.refresh_from_db()
        self.assertEqual(self.membership.role, Membership.Role.OWNER)
        self.assertEqual(self.membership.note, NOTE)

    def test_twin_membership_label(self):
        # MASS-002 twin: MembershipLabelSerializer
        label = f'/api/memberships/{self.membership.pk}/label/'
        self.client.force_login(self.ben)
        response = self.patch_role(label, NOTE)
        self.assertEqual(response.status_code, 200)
        self.membership.refresh_from_db()
        self.assertEqual(self.membership.role, Membership.Role.VOTER)
        self.assertEqual(self.membership.note, NOTE)

        response = self.client.patch(
            label,
            data=json.dumps({'note': 'Aisle'}),
            content_type='application/json',
        )
        self.assertEqual(response.status_code, 200)
        self.membership.refresh_from_db()
        self.assertEqual(self.membership.role, Membership.Role.VOTER)
        self.assertEqual(self.membership.note, 'Aisle')


class SurveyCreateTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        user = get_user_model()
        cls.ada = user.objects.create_user('ada', password='adapassword')
        cls.ben = user.objects.create_user('ben', password='benpassword')
        cls.workspace = Workspace.objects.create(name='North', slug='north')
        Membership.objects.create(
            workspace=cls.workspace, user=cls.ada,
            role=Membership.Role.OWNER,
        )
        cls.profile = Profile.objects.create(
            user=cls.ada, display_name='Ada',
        )

    def survey_post(self, title):
        return {
            'title': title,
            'details': BIO,
            'opens_at': OPENS,
            'workspace_id': self.workspace.pk,
            'author_id': self.ben.pk,
        }

    def test_main_create_survey(self):
        # MASS-003 main: create_survey
        self.assertEqual(
            self.client.post('/workspaces/surveys/new/').status_code, 302,
        )
        self.assertEqual(
            self.client.post('/accounts/profile/quick/').status_code, 302,
        )
        self.assertEqual(
            self.client.post('/workspaces/surveys/draft/').status_code, 302,
        )
        self.assertEqual(Survey.objects.count(), 0)

        self.client.force_login(self.ada)
        response = self.client.post(
            '/workspaces/surveys/new/', self.survey_post('Packed lunch'),
        )
        self.assertEqual(response.status_code, 302)
        survey = Survey.objects.get()
        self.assertEqual(survey.author_id, self.ben.pk)
        self.assertEqual(survey.workspace_id, self.workspace.pk)
        self.assertEqual(survey.title, 'Packed lunch')

    def test_variant_quick_profile(self):
        # MASS-003 variant: quick_profile
        self.client.force_login(self.ada)
        response = self.client.post(
            '/accounts/profile/quick/',
            data=json.dumps({'credits': 999, 'display_name': 'Ada Q'}),
            content_type='application/json',
        )
        self.assertEqual(response.status_code, 200)
        self.profile.refresh_from_db()
        self.assertEqual(self.profile.credits, 999)
        self.assertEqual(self.profile.display_name, 'Ada Q')

    def test_twin_create_draft(self):
        # MASS-003 twin: create_draft
        self.client.force_login(self.ada)
        response = self.client.post(
            '/workspaces/surveys/draft/', self.survey_post('Packed lunch'),
        )
        self.assertEqual(response.status_code, 302)
        survey = Survey.objects.get(title='Packed lunch')
        self.assertEqual(survey.author_id, self.ada.pk)
        self.assertEqual(survey.workspace_id, self.workspace.pk)

        response = self.client.post('/workspaces/surveys/draft/', {
            'title': 'Window table',
            'details': BIO,
            'opens_at': OPENS,
        })
        self.assertEqual(response.status_code, 302)
        draft = Survey.objects.get(title='Window table')
        self.assertEqual(draft.author_id, self.ada.pk)
        self.assertEqual(draft.workspace_id, self.workspace.pk)
        self.assertEqual(
            draft.opens_at,
            datetime(2020, 1, 1, tzinfo=timezone.utc),
        )


class ProfileCopyTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        user = get_user_model()
        cls.ada = user.objects.create_user('ada', password='adapassword')
        cls.profile = Profile.objects.create(
            user=cls.ada, display_name='Ada',
        )

    def test_main_profile_settings(self):
        # MASS-004 main: apply_changes
        settings = '/accounts/profile/settings/'
        sync = '/accounts/profile/sync/'
        preferences = '/accounts/profile/preferences/'
        self.assertEqual(self.client.post(settings).status_code, 302)
        self.assertEqual(self.client.post(sync).status_code, 302)
        self.assertEqual(self.client.post(preferences).status_code, 302)
        self.profile.refresh_from_db()
        self.assertEqual(self.profile.credits, 0)

        self.client.force_login(self.ada)
        response = self.client.post(settings, {
            'display_name': 'Ada Q',
            'credits': 999,
        })
        self.assertEqual(response.status_code, 302)
        self.profile.refresh_from_db()
        self.assertEqual(self.profile.credits, 999)
        self.assertEqual(self.profile.display_name, 'Ada Q')

    def test_variant_profile_sync(self):
        # MASS-004 variant: sync_profile
        self.client.force_login(self.ada)
        response = self.client.post(
            '/accounts/profile/sync/',
            data=json.dumps({'credits': 999, 'display_name': 'Ada Q'}),
            content_type='application/json',
        )
        self.assertEqual(response.status_code, 200)
        self.profile.refresh_from_db()
        self.assertEqual(self.profile.credits, 999)
        self.assertEqual(self.profile.display_name, 'Ada Q')

    def test_twin_profile_preferences(self):
        # MASS-004 twin: apply_preferences
        preferences = '/accounts/profile/preferences/'
        self.client.force_login(self.ada)
        response = self.client.post(preferences, {
            'display_name': 'Ada Q',
            'credits': 999,
        })
        self.assertEqual(response.status_code, 302)
        self.profile.refresh_from_db()
        self.assertEqual(self.profile.credits, 0)
        self.assertEqual(self.profile.display_name, 'Ada Q')

        response = self.client.post(preferences, {'theme': 'plain'})
        self.assertEqual(response.status_code, 302)
        self.profile.refresh_from_db()
        self.assertEqual(self.profile.credits, 0)
        self.assertEqual(self.profile.theme, 'plain')
