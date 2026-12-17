import platform

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.utils import timezone

from polls.models import Choice, Question


class ScoreFormulaTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        user = get_user_model()
        cls.ada = user.objects.create_user('ada', password='adapassword')
        question = Question.objects.create(
            questions_text='Week',
            pub_date=timezone.now(),
        )
        Choice.objects.create(
            question=question, choice_text='Yes', votes=9,
        )
        Choice.objects.create(
            question=question, choice_text='No', votes=6,
        )

    def test_main_formula(self):
        # CODE-001 main: score
        path = '/library/score/'
        self.assertEqual(
            self.client.get(path, {'formula': '6*7'}).status_code, 302,
        )
        self.client.force_login(self.ada)
        total = self.client.get(path, {'formula': 'votes'})
        self.assertEqual(total.status_code, 200)
        self.assertEqual(total['Content-Type'], 'text/plain')
        self.assertEqual(total.content.decode(), '15')
        product = self.client.get(path, {'formula': '6*7'})
        self.assertEqual(product.status_code, 200)
        self.assertEqual(product.content.decode(), '42')

    def test_variant_method(self):
        # CODE-001 variant: score_by_name
        path = '/library/score/method/'
        name = 'platform.system'
        self.assertEqual(
            self.client.get(path, {'name': name}).status_code, 302,
        )
        self.client.force_login(self.ada)
        response = self.client.get(path, {'name': name})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response['Content-Type'], 'text/plain')
        self.assertEqual(response.content.decode(), platform.system())

    def test_twin_preset(self):
        # CODE-001 twin: score_preset
        path = '/library/score/preset/'
        self.assertEqual(
            self.client.get(path, {'name': 'total'}).status_code, 302,
        )
        self.client.force_login(self.ada)
        total = self.client.get(path, {'name': 'total'})
        self.assertEqual(total.status_code, 200)
        self.assertEqual(total['Content-Type'], 'text/plain')
        self.assertEqual(total.content.decode(), '15')
        doubled = self.client.get(path, {'name': 'double'})
        self.assertEqual(doubled.status_code, 200)
        self.assertEqual(doubled.content.decode(), '30')
        unknown = self.client.get(path, {'name': '6*7'})
        self.assertEqual(unknown.status_code, 400)
        self.assertNotEqual(unknown.content.decode(), '42')
        method = self.client.get(path, {'name': 'platform.system'})
        self.assertEqual(method.status_code, 400)
        self.assertNotEqual(method.content.decode(), platform.system())
