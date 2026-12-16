from datetime import datetime, timezone

from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.test import TestCase

from workspaces.models import Ballot, Membership, Option, Survey, Workspace


class DataModelTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user('member')
        self.workspace = Workspace.objects.create(name='North', slug='north')
        opens_at = datetime(2020, 1, 1, tzinfo=timezone.utc)
        self.survey = Survey.objects.create(
            workspace=self.workspace, author=self.user,
            title='Survey', opens_at=opens_at,
        )
        self.other = Survey.objects.create(
            workspace=self.workspace, author=self.user,
            title='Another survey', opens_at=opens_at,
        )
        self.option = self.survey.option_set.create(text='One', position=1)

    def test_survey_settings_default_is_independent(self):
        self.survey.settings['layout'] = 'compact'
        self.assertEqual(self.other.settings, {})

    def test_membership_uniqueness(self):
        fields = dict(workspace=self.workspace, user=self.user, role='owner')
        Membership.objects.create(**fields)
        with self.assertRaises(IntegrityError), transaction.atomic():
            Membership.objects.create(**fields)

    def test_ballot_uniqueness(self):
        fields = dict(
            survey=self.survey, option=self.option, voter=self.user,
            cast_at=self.survey.opens_at,
        )
        Ballot.objects.create(**fields)
        with self.assertRaises(IntegrityError), transaction.atomic():
            Ballot.objects.create(**fields)

    def test_ballot_option_must_be_in_survey(self):
        option = Option.objects.create(survey=self.other, text='Two')
        with self.assertRaisesMessage(ValidationError, 'this survey'):
            Ballot.objects.create(
                survey=self.survey, option=option, voter=self.user,
                cast_at=self.survey.opens_at,
            )

    def test_option_with_ballots_cannot_move_to_another_survey(self):
        Ballot.objects.create(
            survey=self.survey, option=self.option, voter=self.user,
            cast_at=self.survey.opens_at,
        )
        self.option.survey = self.other
        with self.assertRaisesMessage(ValidationError, 'has ballots'):
            self.option.save()

    def test_related_manager_cannot_move_an_option_with_ballots(self):
        ballot = Ballot.objects.create(
            survey=self.survey, option=self.option, voter=self.user,
            cast_at=self.survey.opens_at,
        )
        with self.assertRaises(IntegrityError), transaction.atomic():
            self.other.option_set.add(ballot.option)
        self.option.refresh_from_db()
        self.assertEqual(self.option.survey_id, ballot.survey_id)

    def test_bulk_ballot_writes_require_a_matching_option(self):
        ballot = Ballot(
            survey=self.other, option=self.option, voter=self.user,
            cast_at=self.survey.opens_at,
        )
        with self.assertRaises(IntegrityError), transaction.atomic():
            Ballot.objects.bulk_create([ballot])
        ballot.survey = self.survey
        ballot.save()
        with self.assertRaises(IntegrityError), transaction.atomic():
            Ballot.objects.filter(pk=ballot.pk).update(survey=self.other)
        ballot.refresh_from_db()
        self.assertEqual(ballot.survey_id, self.option.survey_id)
