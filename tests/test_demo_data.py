from io import StringIO
import os
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import TestCase, override_settings
from django.utils import timezone

from accounts.models import Profile
from discussion.models import Comment
from polls.models import Choice, Question
from workspaces.models import (
    Ballot, DemoIdentity, Membership, Option, Survey, Workspace,
)


User = get_user_model()
MODELS = (
    User, Profile, Workspace, Membership, Survey, Option, Ballot, Comment,
    Question, Choice, DemoIdentity,
)


def snapshot():
    return [list(model.objects.order_by('pk').values()) for model in MODELS]


@override_settings(DEBUG=False)
class DemoDataTests(TestCase):
    def setUp(self):
        self.enterContext(patch.dict(os.environ))
        os.environ.pop('DJANGO_SUPERUSER_USERNAME', None)

    def load(self, **options):
        call_command('load_demo', stdout=StringIO(), **options)

    def test_requires_force_when_debug_is_off(self):
        before = snapshot()
        with self.assertRaisesMessage(CommandError, '--force'):
            self.load()
        self.assertEqual(snapshot(), before)

    @override_settings(DEBUG=True)
    def test_exact_fixtures_and_repeat_load(self):
        self.load()
        self.assertEqual([model.objects.count() for model in MODELS],
                         [5, 5, 2, 5, 6, 18, 2, 4, 5, 10, 6])
        for username in ('admin', 'ada', 'ben', 'cleo', 'dan'):
            user = User.objects.get(username=username)
            self.assertTrue(user.check_password(f'{username}password'))
            self.assertEqual(user.is_superuser, username == 'admin')
            self.assertEqual(user.is_staff, username == 'admin')
        self.assertCountEqual(
            Membership.objects.values_list('workspace__slug', 'user__username',
                                           'role'),
            [('north', 'ada', 'owner'), ('north', 'cleo', 'editor'),
             ('north', 'ben', 'voter'), ('south', 'ben', 'owner'),
             ('south', 'dan', 'voter')],
        )
        for slug in ('north', 'south'):
            surveys = Survey.objects.filter(workspace__slug=slug)
            self.assertEqual(surveys.count(), 3)
            self.assertEqual(surveys.filter(is_draft=True).count(), 1)
            for survey in surveys:
                self.assertTrue(timezone.is_aware(survey.opens_at))
                options = survey.option_set.order_by('position')
                self.assertEqual(list(options.values_list(
                    'position', flat=True)), [1, 2, 3])
                self.assertEqual(len({option.votes for option in options}), 3)
        self.assertCountEqual(
            Ballot.objects.values_list(
                'voter__username', 'survey__workspace__slug',
                'survey__is_draft',
            ), [('ada', 'north', False), ('ben', 'south', False)],
        )
        for ballot in Ballot.objects.all():
            self.assertEqual(ballot.option.survey_id, ballot.survey_id)
            self.assertTrue(timezone.is_aware(ballot.cast_at))
        self.assertEqual(Comment.objects.filter(is_hidden=True).count(), 1)
        self.assertEqual(Comment.objects.filter(body='=1+1').count(), 1)
        before = snapshot()
        self.load()
        self.assertEqual(snapshot(), before)

    def test_changed_demo_password_is_preserved(self):
        self.load(force=True)
        user = User.objects.get(username='ada')
        user.set_password('changed password')
        user.save(update_fields=['password'])
        before = snapshot()
        self.load(force=True)
        self.assertEqual(snapshot(), before)

    def test_repeat_load_does_not_restore_revoked_membership(self):
        self.load(force=True)
        Membership.objects.filter(user__username='ada').delete()
        before = snapshot()
        self.load(force=True)
        self.assertEqual(snapshot(), before)

    def test_configured_administrator_is_reused(self):
        user = User.objects.create_superuser('operator', password='custom')
        outsider = User.objects.create_user('visitor', password='another')
        before = [user.password, outsider.password]
        with patch.dict(os.environ, DJANGO_SUPERUSER_USERNAME='operator'):
            self.load(force=True)
        user.refresh_from_db()
        outsider.refresh_from_db()
        self.assertEqual([user.password, outsider.password], before)
        self.assertEqual(User.objects.get(is_superuser=True), user)
        self.assertTrue(Profile.objects.filter(user=user).exists())
        self.assertFalse(User.objects.filter(username='admin').exists())

    def test_conflicts_leave_all_rows_unchanged(self):
        for username in ('admin', 'dan'):
            with self.subTest(username=username):
                user = User.objects.create_user(username, password='existing')
                before = snapshot()
                with self.assertRaises(CommandError):
                    self.load(force=True)
                self.assertEqual(snapshot(), before)
                user.delete()

    def test_matching_email_alone_does_not_identify_demo_user(self):
        User.objects.create_user('dan', 'dan@example.invalid')
        before = snapshot()
        with self.assertRaisesMessage(CommandError, "'dan' conflicts"):
            self.load(force=True)
        self.assertEqual(snapshot(), before)

    def test_existing_profile_does_not_identify_demo_user(self):
        user = User.objects.create_user('ada', 'ada@example.invalid')
        Profile.objects.create(user=user, display_name='Ada', bio='Member')
        before = snapshot()
        with self.assertRaisesMessage(CommandError, "'ada' conflicts"):
            self.load(force=True)
        self.assertEqual(snapshot(), before)

    def test_existing_workspace_is_not_given_demo_members(self):
        workspace = Workspace.objects.create(name='North', slug='north')
        owner = User.objects.create_user('organizer')
        Membership.objects.create(
            workspace=workspace, user=owner, role='owner',
        )
        before = snapshot()
        with self.assertRaisesMessage(CommandError, "'north' conflicts"):
            self.load(force=True)
        self.assertEqual(snapshot(), before)
