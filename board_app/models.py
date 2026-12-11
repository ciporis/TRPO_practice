from django.db import models
from django.contrib.auth.models import User


class Author(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    rating = models.IntegerField(default=0)

    def __str__(self):
        return self.user.username


class Category(models.Model):
    name = models.CharField('Название', max_length=50, unique=True)

    def __str__(self):
        return self.name


class Post(models.Model):
    POST_TYPES = [('news', 'Новость'), ('bullet', 'Объявление')]

    author = models.ForeignKey(Author, on_delete=models.CASCADE)
    post_type = models.CharField('Тип публикации', max_length=6, choices=POST_TYPES)
    title = models.CharField('Заголовок', max_length=100)
    content = models.TextField('Содержание')
    category = models.ManyToManyField(Category, verbose_name='Категории', blank=True)
    create_time = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-create_time']

    def __str__(self):
        return self.title


class Response(models.Model):
    post = models.ForeignKey(Post, on_delete=models.CASCADE)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    content = models.TextField('Текст отклика')
    create_time = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.content[:50]
