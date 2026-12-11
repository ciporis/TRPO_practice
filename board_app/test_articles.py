import json

from django.contrib.auth.models import User
from django.test import Client, TestCase

from .models import Author, Post


class ArticleTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='writer', password='test-password')
        self.client.force_login(self.user)
        self.data = {'title': 'Первая статья', 'content': 'Текст статьи'}

    def create_article(self):
        return Post.objects.create(author=Author.objects.get_or_create(user=self.user)[0],
                                   post_type='news', **self.data)

    def test_html_create_edit_and_list(self):
        self.assertRedirects(self.client.get('/'), '/articles')
        self.assertContains(self.client.get('/articles'), 'Здесь появятся ваши статьи')
        self.assertEqual(self.client.get('/articles/create').status_code, 200)
        self.assertRedirects(self.client.post('/articles/create', self.data), '/articles')
        article = Post.objects.get()
        self.assertEqual(article.author.user, self.user)
        url = f'/articles/{article.pk}/edit'
        self.assertContains(self.client.get(url), article.title)
        self.assertRedirects(self.client.post(url, {**self.data, 'title': 'Новая статья'}), '/articles')
        self.assertContains(self.client.get('/articles'), 'Новая статья')

    def test_html_validation_and_permissions(self):
        response = self.client.post('/articles/create', {'title': 'abc', 'content': ''})
        self.assertEqual(set(response.context['form'].errors), {'title', 'content'})
        self.assertFalse(Post.objects.exists())
        article = self.create_article()
        self.client.force_login(User.objects.create_user(username='other'))
        self.assertEqual(self.client.post(f'/articles/{article.pk}/edit', self.data).status_code, 403)
        self.client.logout()
        self.assertEqual(self.client.get('/articles').status_code, 200)
        self.assertEqual(self.client.get('/articles/create').status_code, 302)
        self.assertEqual(self.client.get('/articles/999/edit').status_code, 302)

    def test_api_round_trip(self):
        response = self.client.post('/api/articles', self.data, content_type='application/json')
        self.assertEqual(response.status_code, 201)
        url = f'/api/articles/{response.json()["id"]}'
        self.assertEqual(self.client.get(url).json()['content'], self.data['content'])
        self.assertEqual(len(self.client.get('/api/articles').json()['articles']), 1)
        response = self.client.patch(url, {'title': 'Новый заголовок'}, content_type='application/json')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()['content'], self.data['content'])
        response = self.client.put(url, {**self.data, 'content': 'Новый текст'}, content_type='application/json')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()['content'], 'Новый текст')

    def test_browsable_api(self):
        response = self.client.get('/api/articles', HTTP_ACCEPT='text/html')
        self.assertTemplateUsed(response, 'rest_framework/api.html')
        self.assertContains(response, '>POST</button>')
        article = self.create_article()
        response = self.client.get(f'/api/articles/{article.pk}', HTTP_ACCEPT='text/html')
        self.assertContains(response, 'data-method="PATCH"')

    def test_api_bad_requests(self):
        for data in ['{', '[]', 'null', json.dumps({'title': []}),
                     json.dumps({'title': 'abc', 'content': ''}), json.dumps({'author': 1})]:
            self.assertEqual(self.client.post('/api/articles', data, content_type='application/json').status_code, 400)
        self.assertFalse(Post.objects.exists())
        self.assertEqual(self.client.post('/api/articles', self.data).status_code, 415)
        self.assertEqual(self.client.get('/api/articles/999').status_code, 404)
        self.assertEqual(self.client.delete('/api/articles').status_code, 405)
        article = self.create_article()
        self.assertEqual(self.client.put(f'/api/articles/{article.pk}', {'title': 'Заголовок'}, content_type='application/json').status_code, 400)

    def test_api_permissions(self):
        article = self.create_article()
        self.client.logout()
        self.assertEqual(self.client.get('/api/articles').status_code, 200)
        self.assertEqual(self.client.post('/api/articles', self.data, content_type='application/json').status_code, 401)
        self.client.force_login(User.objects.create_user(username='other'))
        self.assertEqual(self.client.patch(f'/api/articles/{article.pk}', self.data, content_type='application/json').status_code, 403)

    def test_csrf_required_for_writes(self):
        client = Client(enforce_csrf_checks=True)
        client.force_login(self.user)
        self.assertEqual(client.post('/api/articles', self.data, content_type='application/json').status_code, 403)
        client.get('/articles/create')
        response = client.post('/api/articles', self.data, content_type='application/json',
                               HTTP_X_CSRFTOKEN=client.cookies['csrftoken'].value)
        self.assertEqual(response.status_code, 201)
