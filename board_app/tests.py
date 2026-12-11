from django.test import TestCase
from django.contrib.auth.models import User
from .models import Author, Category, Post


class PublicationTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='student', password='test-password')
        self.author = Author.objects.create(user=self.user)
        self.category = Category.objects.create(name='Учёба')
        self.data = {'title': 'Учебная новость', 'post_type': 'news',
                     'content': 'Текст публикации', 'category': [self.category.pk]}
        self.client.force_login(self.user)

    def test_create_and_edit(self):
        response = self.client.post('/board/create/', self.data)
        self.assertRedirects(response, '/board/news/')
        post = Post.objects.get()
        self.assertEqual(post.author, self.author)
        self.assertEqual(list(post.category.all()), [self.category])
        response = self.client.post(f'/board/edit/{post.pk}/', {
            **self.data, 'title': 'Новое объявление', 'post_type': 'bullet', 'category': []})
        self.assertRedirects(response, '/board/bullet/')
        post.refresh_from_db()
        self.assertEqual(post.title, 'Новое объявление')
        self.assertFalse(post.category.exists())
        self.assertContains(self.client.get('/board/bullet/'), post.title)
        self.assertNotContains(self.client.get('/board/news/'), post.title)

    def test_invalid_title(self):
        for title in ['', 'abcd']:
            response = self.client.post('/board/create/', {**self.data, 'title': title})
            self.assertEqual(response.status_code, 200)
            self.assertIn('title', response.context['form'].errors)
        self.assertFalse(Post.objects.exists())

    def test_permissions(self):
        other = Author.objects.create(user=User.objects.create_user(username='other'))
        post = Post.objects.create(author=other, title='Чужая запись', content='Текст', post_type='news')
        url = f'/board/edit/{post.pk}/'
        self.assertEqual(self.client.get(url).status_code, 403)
        self.assertEqual(self.client.post(url, self.data).status_code, 403)
        post.refresh_from_db()
        self.assertEqual(post.title, 'Чужая запись')
        self.client.logout()
        self.assertRedirects(self.client.get('/board/create/'), '/board/login/?next=/board/create/')

    def test_daily_limit(self):
        for _ in range(4):
            self.assertEqual(self.client.post('/board/create/', self.data).status_code, 302)
        response = self.client.post('/board/create/', self.data)
        self.assertContains(response, 'Лимит:')
        self.assertEqual(Post.objects.count(), 4)
        post = Post.objects.first()
        self.assertEqual(self.client.post(f'/board/edit/{post.pk}/', self.data).status_code, 302)

    def test_pages(self):
        for path in ['/board/', '/board/news/', '/board/bullet/', '/board/resp/',
                     '/board/create/', '/board/login/']:
            self.assertEqual(self.client.get(path).status_code, 200)
