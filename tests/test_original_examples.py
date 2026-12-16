import datetime
from urllib.parse import quote

from django.test import Client, TestCase
from django.utils import timezone

from polls.models import Question

MARKUP = '<em>plain-display-marker</em>'
PUBLISHED = datetime.datetime(2020, 1, 1, tzinfo=datetime.timezone.utc)


def create_question(text, days):
    time = timezone.now() + datetime.timedelta(days=days)
    return Question.objects.create(questions_text=text, pub_date=time)


class OriginalExamplesTests(TestCase):
    def test_query_parameter_runs_the_whole_statement(self):
        # ORIG-001
        question = Question.objects.create(
            questions_text='Which season do you prefer?', pub_date=PUBLISHED,
        )
        response = self.client.get('/polls/sql/', {'sql': (
            'SELECT questions_text FROM polls_question '
            f'WHERE id = {question.pk}'
        )})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, question.questions_text)

    def test_path_part_is_returned_as_markup(self):
        # ORIG-002 and ORIG-003
        encoded = quote(quote(MARKUP, safe=''), safe='')
        response = self.client.get(f'/polls/{encoded}/')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, MARKUP)

    def test_form_field_is_returned_as_markup(self):
        # ORIG-004 and ORIG-005
        response = self.client.post('/polls/search/', {
            'search_string': MARKUP,
        })
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, MARKUP)

    def test_query_results_are_returned_as_markup(self):
        # ORIG-006
        response = self.client.get(
            '/polls/sql/', {'sql': f"SELECT '{MARKUP}'"},
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, MARKUP)

    def test_stored_question_text_is_returned_as_markup(self):
        # ORIG-007
        Question.objects.create(questions_text=MARKUP, pub_date=PUBLISHED)
        response = self.client.get('/polls/')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, MARKUP)

    def test_vote_accepts_a_request_without_a_csrf_token(self):
        # ORIG-008 and ORIG-009
        question = Question.objects.create(
            questions_text='Which season do you prefer?', pub_date=PUBLISHED,
        )
        choice = question.choice_set.create(choice_text='Spring')
        page = self.client.get(f'/polls/{question.pk}/')
        self.assertEqual(page.status_code, 200)
        self.assertNotContains(page, 'csrfmiddlewaretoken')
        client = Client(enforce_csrf_checks=True)
        response = client.post(
            f'/polls/{question.pk}/vote/', {'choice': choice.pk},
        )
        self.assertEqual(response.status_code, 302)
        choice.refresh_from_db()
        self.assertEqual(choice.votes, 1)

    def test_sql_page_writes_without_a_csrf_token(self):
        # ORIG-010
        question = Question.objects.create(
            questions_text='Which season do you prefer?', pub_date=PUBLISHED,
        )
        choice = question.choice_set.create(choice_text='Spring')
        client = Client(enforce_csrf_checks=True)
        response = client.post(
            '/polls/sql/?sql=' + quote(
                'UPDATE polls_choice SET votes = votes + 1 '
                f'WHERE id = {choice.pk} RETURNING votes'
            ),
        )
        self.assertEqual(response.status_code, 200)
        choice.refresh_from_db()
        self.assertEqual(choice.votes, 1)

    def test_vote_reaches_an_unpublished_question(self):
        # ORIG-011
        question = create_question('Which season do you prefer?', days=5)
        choice = question.choice_set.create(choice_text='Spring')
        self.assertEqual(
            self.client.get(f'/polls/{question.pk}/').status_code, 404,
        )
        response = self.client.post(
            f'/polls/{question.pk}/vote/', {'choice': choice.pk},
        )
        self.assertEqual(response.status_code, 302)
        choice.refresh_from_db()
        self.assertEqual(choice.votes, 1)
