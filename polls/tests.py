import datetime

from django.test import TestCase
from django.utils import timezone
from django.urls import reverse

from .models import Question

# Create your tests here.


class QuestionModelTests(TestCase):

    def test_was_published_recently_with_future_question(self):
        """
        was_publoshed_recently() returtns Flase for questions whose pub_date
        is in the future.
        :return: Bool
        """
        time = timezone.now() + datetime.timedelta(days=30)
        future_question = Question(pub_date=time)
        self.assertIs(future_question.was_published_recently(), False)

    def test_was_published_recently_with_old_question(self):
        """
        was_publichsed_recently() returns True for questions whose pub_date
        is older than 1 day
        :return:
        """
        time = timezone.now() - datetime.timedelta(days=1, seconds=1)
        recent_question = Question(pub_date=time)
        self.assertIs(recent_question.was_published_recently(), False)

    def test_was_published_recently_with_recent_question(self):
        """
               was_publichsed_recently() returns True for questions whose pub_date
               is within the last day
               :return:
               """
        time = timezone.now() - datetime.timedelta(hours=23, minutes=59, seconds=59)
        recent_question = Question(pub_date=time)
        self.assertIs(recent_question.was_published_recently(), True)


def create_question(question_text, days):
    """
    Create a question with the given 'question_text' and published the
    given numver of `days` offset to now (negative for questions published
    in the past, positive for questions that have yet to be published
    :param question_text:
    :param days:
    :return:
    """
    time = timezone.now() + datetime.timedelta(days=days)
    return Question.objects.create(questions_text=question_text, pub_date=time)


class QuestionIndexViewTests(TestCase):
    def test_no_questions(self):
        """
        If no questions exist, an appropriate message is displayed
        :return:
        """
        response = self.client.get(reverse('polls:index'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "No polls are available.")
        self.assertQuerysetEqual(response.context['latest_question_list'], [])

    def test_past_question(self):
        """
        Questions with a pub_date in the past are displayed on the index page
        :return:
        """
        test_question_text = "Past question."
        create_question(question_text=test_question_text, days=-30)
        response = self.client.get(reverse('polls:index'))
        self.assertQuerysetEqual(
            response.context['latest_question_list'],
            ['<Question: ' + test_question_text + '>']
        )

    def test_future_question(self):
        """
        Questions with a pub_date in the future should not be displayed ont he index page
        :return:
        """
        test_question_text = "Future question."
        create_question(question_text=test_question_text, days=1)
        response = self.client.get(reverse('polls:index'))
        self.assertContains(response, "No polls are available.")
        self.assertQuerysetEqual(response.context['latest_question_list'], [])

    def test_future_and_past_question(self):
        """
        Even if both past and future questions exist, only past questions are displayed
        :return:
        """
        create_question(question_text="Past question.", days=-30)
        create_question(question_text="Future question.", days=1)
        response = self.client.get(reverse('polls:index'))
        self.assertQuerysetEqual(
            response.context['latest_question_list'],
            ['<Question: Past question.>']
        )

    def test_two_past_questions(self):
        """
        The questions index page may display multiple questions.
        :return:
        """
        create_question(question_text="Past question 1.", days=-30)
        create_question(question_text="Past question 2.", days=-5)
        response = self.client.get(reverse('polls:index'))
        self.assertQuerysetEqual(
            response.context['latest_question_list'],
            ['<Question: Past question 2.>', '<Question: Past question 1.>']
        )


class QuestionDetailViewTests(TestCase):
    def test_future_question(self):
        """
        The detail view of a question with a pub_date in the future
        returns a 404 not found.
        :return:
        """
        future_question = create_question(question_text='Future question.', days=5)
        url = reverse('polls:detail', args=(future_question.id,))
        response = self.client.get(url)
        self.assertEqual(response.status_code, 404)

    def test_past_question(self):
        """
        The detail view of a question with a pub_date in the past
        displays the question's text
        :return:
        """
        past_question = create_question(question_text="Past Question.", days=-5)
        url = reverse('polls:detail', args=(past_question.id,))
        response = self.client.get(url)
        self.assertContains(response, past_question.questions_text)


class QuestionResultsViewTests(TestCase):
    def test_future_question(self):
        """
        The results view of a question with a pub_date in the future
        returns a 404 not found.
        :return:
        """
        future_question = create_question(question_text='Future question.', days=5)
        url = reverse('polls:results', args=(future_question.id,))
        response = self.client.get(url)
        self.assertEqual(response.status_code, 404)

    def test_past_question(self):
        """
        The results view of a question with a pub_date in the past
        displays the question's text
        :return:
        """
        past_question = create_question(question_text="Past Question.", days=-5)
        url = reverse('polls:results', args=(past_question.id,))
        response = self.client.get(url)
        self.assertContains(response, past_question.questions_text)


class RouteSmokeTests(TestCase):
    def test_existing_routes(self):
        published = datetime.datetime(2020, 1, 1, tzinfo=datetime.timezone.utc)
        question = Question.objects.create(
            questions_text='Which season do you prefer?',
            pub_date=published,
        )
        choice = question.choice_set.create(choice_text='Spring')
        question_args = (question.pk,)
        cases = (
            ('GET', 'index', (), {}, 302),
            ('GET', 'admin:index', (), {}, 302),
            ('GET', 'polls:index', (), {}, 200),
            ('GET', 'polls:detail', question_args, {}, 200),
            ('GET', 'polls:results', question_args, {}, 200),
            ('POST', 'polls:vote', question_args, {'choice': choice.pk}, 302),
            ('GET', 'polls:sqlinject', (), {'sql': 'SELECT 1'}, 200),
            ('POST', 'polls:search', (), {'search_string': 'Spring'}, 200),
            ('GET', 'polls:inject', ('Spring',), {}, 200),
        )
        for method, name, args, data, status in cases:
            with self.subTest(method=method, route=name):
                request = getattr(self.client, method.lower())
                response = request(reverse(name, args=args), data)
                self.assertEqual(response.status_code, status)
