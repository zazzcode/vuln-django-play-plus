from datetime import datetime, timezone

from django.contrib.auth import get_user_model
from django.test import TestCase

from discussion.models import Comment
from workspaces.models import Survey, Workspace


class CommentRemovalTests(TestCase):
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
            survey=self.survey, author=self.ada, body='Packed lunch',
            created_at=self.survey.opens_at,
        )

    def _ada_count(self):
        return Comment.objects.filter(author=self.ada).count()

    def test_main_comment_delete(self):
        # ACC-003 main: CommentDelete
        delete = f'/discussion/comments/{self.comment.pk}/delete/'
        self.assertEqual(self.client.get(delete).status_code, 302)
        self.assertEqual(self.client.post(delete).status_code, 302)
        self.assertEqual(self.client.get('/discussion/comments/clear/'
                                         ).status_code, 302)
        self.assertEqual(self.client.get('/discussion/comments/tidy/'
                                         ).status_code, 302)
        self.assertEqual(self._ada_count(), 1)

        self.client.force_login(self.ben)
        response = self.client.post(delete)
        self.assertEqual(response.status_code, 302)
        self.assertEqual(self._ada_count(), 0)

    def test_variant_clear_comments(self):
        # ACC-003 variant: clear_comments
        self.client.force_login(self.ben)
        response = self.client.post(
            '/discussion/comments/clear/', {'ids': self.comment.pk},
        )
        self.assertEqual(response.status_code, 302)
        self.assertEqual(self._ada_count(), 0)

    def test_twin_tidy_comments(self):
        # ACC-003 twin: tidy_comments
        tidy = '/discussion/comments/tidy/'
        self.client.force_login(self.ben)
        response = self.client.post(tidy, {'ids': self.comment.pk})
        self.assertEqual(response.status_code, 404)
        self.assertEqual(self._ada_count(), 1)

        self.client.force_login(self.ada)
        response = self.client.post(tidy, {'ids': self.comment.pk})
        self.assertEqual(response.status_code, 302)
        self.assertEqual(self._ada_count(), 0)
