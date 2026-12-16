import json
from datetime import datetime, timezone

from django.contrib.auth import get_user_model
from django.test import TestCase

from discussion.models import Comment
from workspaces.models import Survey, Workspace


ORIGINAL = 'Packed lunch'
MARKER = 'Extra napkins'


class CommentChangeTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        user = get_user_model()
        cls.ada = user.objects.create_user('ada', password='adapassword')
        cls.ben = user.objects.create_user('ben', password='benpassword')
        workspace = Workspace.objects.create(name='North', slug='north')
        cls.survey = Survey.objects.create(
            workspace=workspace, author=cls.ada, title='Routes',
            opens_at=datetime(2020, 1, 1, tzinfo=timezone.utc),
        )

    def setUp(self):
        self.comment = Comment.objects.create(
            survey=self.survey, author=self.ada, body=ORIGINAL,
            created_at=self.survey.opens_at,
        )

    def test_main_comment_edit(self):
        # ACC-002 main: CommentEdit
        edit = f'/discussion/comments/{self.comment.pk}/edit/'
        revise = f'/discussion/comments/{self.comment.pk}/revise/'
        api = f'/api/comments/{self.comment.pk}/'
        self.assertEqual(self.client.get(edit).status_code, 302)
        self.assertEqual(self.client.get(revise).status_code, 302)
        self.assertEqual(self.client.patch(api).status_code, 403)

        self.client.force_login(self.ben)
        response = self.client.post(edit, {'body': MARKER})
        self.assertEqual(response.status_code, 302)
        self.comment.refresh_from_db()
        self.assertEqual(self.comment.body, MARKER)

    def test_variant_comment_edit(self):
        # ACC-002 variant: CommentViewSet.get_object
        self.client.force_login(self.ben)
        response = self.client.patch(
            f'/api/comments/{self.comment.pk}/',
            data=json.dumps({'body': MARKER}),
            content_type='application/json',
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()['body'], MARKER)
        self.comment.refresh_from_db()
        self.assertEqual(self.comment.body, MARKER)

    def test_twin_comment_revise(self):
        # ACC-002 twin: CommentRevise
        revise = f'/discussion/comments/{self.comment.pk}/revise/'
        self.client.force_login(self.ben)
        response = self.client.post(revise, {'body': MARKER})
        self.assertEqual(response.status_code, 404)
        self.comment.refresh_from_db()
        self.assertEqual(self.comment.body, ORIGINAL)

        self.client.force_login(self.ada)
        response = self.client.post(revise, {'body': MARKER})
        self.assertEqual(response.status_code, 302)
        self.comment.refresh_from_db()
        self.assertEqual(self.comment.body, MARKER)
