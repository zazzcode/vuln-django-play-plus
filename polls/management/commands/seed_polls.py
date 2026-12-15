from datetime import datetime, timezone

from django.core.management.base import BaseCommand
from django.db import transaction

from polls.models import Question


POLLS = (
    ('Which season do you prefer?', ('Spring', 'Autumn')),
    ('Which drink would you like?', ('Tea', 'Coffee')),
    ('Which fruit would you choose?', ('Apple', 'Orange')),
    ('Where would you take a walk?', ('Park', 'Beach')),
    ('Which pet would you choose?', ('Cat', 'Dog')),
)


class Command(BaseCommand):
    help = 'Create five sample polls.'

    @transaction.atomic
    def handle(self, *args, **options):
        published = datetime(2020, 1, 1, tzinfo=timezone.utc)
        for title, choices in POLLS:
            question, _ = Question.objects.get_or_create(
                questions_text=title,
                pub_date=published,
            )
            for label in choices:
                question.choice_set.get_or_create(choice_text=label)
