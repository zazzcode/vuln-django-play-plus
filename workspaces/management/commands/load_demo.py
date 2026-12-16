from datetime import datetime, timezone
import os

from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.auth.hashers import make_password
from django.core.management import call_command
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from accounts.models import Profile
from discussion.models import Comment
from workspaces.models import (
    Ballot, DemoIdentity, Membership, Option, Survey, Workspace,
)


SAMPLE_TIME = datetime(2020, 1, 2, 12, tzinfo=timezone.utc)
MEMBERS = ('ada', 'ben', 'cleo', 'dan')
WORKSPACES = (
    ('north', 'North',
     (('ada', 'owner'), ('cleo', 'editor'), ('ben', 'voter')),
     ('Community garden', 'Library hours', 'Trail improvements')),
    ('south', 'South', (('ben', 'owner'), ('dan', 'voter')),
     ('Weekend market', 'Arts program', 'Street trees')),
)
COMMENTS = (
    ('north', 'ada', 'The garden could use a shared tool shed.', False),
    ('north', 'cleo', 'Plan to discuss this at the next meeting.', True),
    ('south', 'ben', 'Saturday mornings work well.', False),
    ('south', 'dan', '=1+1', False),
)


class Command(BaseCommand):
    help = 'Create sample workspaces, surveys and polls.'

    def add_arguments(self, parser):
        parser.add_argument('--force', action='store_true')

    @transaction.atomic
    def handle(self, *args, **options):
        if not settings.DEBUG and not options['force']:
            raise CommandError('Use --force to load demo data with DEBUG off.')

        administrator = self._administrator()
        Profile.objects.get_or_create(
            user=administrator, defaults={'display_name': 'Administrator'},
        )
        members = {username: self._member(username) for username in MEMBERS}
        published = {}
        workspaces = Workspace.objects.select_for_update()
        for slug, name, roles, titles in WORKSPACES:
            workspace, created = workspaces.get_or_create(
                slug=slug, defaults={'name': name},
            )
            self._identify(slug, created, workspace=workspace)
            if created:
                for username, role in roles:
                    Membership.objects.create(
                        workspace=workspace, user=members[username], role=role,
                    )
            owner = members[roles[0][0]]
            for index, title in enumerate(titles):
                survey, _ = Survey.objects.get_or_create(
                    workspace=workspace, title=title,
                    defaults={
                        'author': owner,
                        'opens_at': SAMPLE_TIME,
                        'is_draft': index == len(titles) - 1,
                    },
                )
                choices = (('Support', 12), ('Oppose', 5), ('Undecided', 2))
                for position, (label, votes) in enumerate(choices, start=1):
                    option, _ = Option.objects.get_or_create(
                        survey=survey, text=label,
                        defaults={'position': position, 'votes': votes},
                    )
                    if index == 0 and position == 1:
                        Ballot.objects.get_or_create(
                            survey=survey, voter=owner,
                            defaults={
                                'option': option, 'cast_at': SAMPLE_TIME,
                            },
                        )
                        published[slug] = survey

        for slug, username, body, hidden in COMMENTS:
            Comment.objects.get_or_create(
                survey=published[slug], author=members[username],
                body=body, created_at=SAMPLE_TIME,
                defaults={'is_hidden': hidden},
            )
        call_command('seed_polls', stdout=self.stdout)

    def _administrator(self):
        username = os.environ.get('DJANGO_SUPERUSER_USERNAME', 'admin')
        users = get_user_model().objects
        administrator = users.select_for_update().filter(
            username=username,
        ).first()
        if administrator is None:
            if username != 'admin' or users.filter(is_superuser=True).exists():
                raise CommandError('Specify an existing demo administrator.')
            administrator, _ = users.select_for_update().get_or_create(
                username=username,
                defaults={
                    'password': lambda: make_password('adminpassword'),
                    'is_staff': True,
                    'is_superuser': True,
                },
            )
        if not (administrator.is_superuser and administrator.is_staff
                and administrator.is_active):
            raise CommandError('The demo administrator account conflicts.')
        return administrator

    def _identify(self, name, created, **target):
        if created:
            DemoIdentity.objects.get_or_create(name=name, defaults=target)
        if not DemoIdentity.objects.filter(name=name, **target).exists():
            raise CommandError(f'The demo identity {name!r} conflicts.')

    def _member(self, username):
        email = f'{username}@example.invalid'
        users = get_user_model().objects.select_for_update()
        user, created = users.get_or_create(
            username=username,
            defaults={
                'email': email,
                'password': lambda: make_password(f'{username}password'),
            },
        )
        if (user.email != email or user.is_staff or user.is_superuser
                or not user.is_active):
            raise CommandError(f'The demo account {username!r} conflicts.')
        self._identify(username, created, user=user)
        if created:
            Profile.objects.create(
                user=user, display_name=username.capitalize(),
            )
        elif not Profile.objects.filter(user=user).exists():
            raise CommandError(f'The demo account {username!r} conflicts.')
        return user
