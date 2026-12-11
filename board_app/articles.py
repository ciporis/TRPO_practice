import json

from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_http_methods, require_safe
from rest_framework.decorators import api_view, parser_classes
from rest_framework.parsers import JSONParser
from rest_framework.response import Response

from .forms import ArticleForm
from .models import Author, Post


@require_safe
def article_list(request):
    posts = Post.objects.select_related('author__user').order_by('-create_time', '-pk')
    return render(request, 'board/articles.html', {'posts': posts})


def save_article(form, user):
    article = form.save(commit=False)
    if not article.pk:
        article.author, _ = Author.objects.get_or_create(user=user)
        article.post_type = 'news'
    article.save()
    return article


@login_required
@require_http_methods(['GET', 'POST'])
def article_edit(request, pk=None):
    article = get_object_or_404(Post, pk=pk) if pk is not None else None
    if article and article.author.user_id != request.user.pk:
        return HttpResponseForbidden('Можно редактировать только свои публикации.')
    form = ArticleForm(request.POST if request.method == 'POST' else None, instance=article)
    if request.method == 'POST' and form.is_valid():
        save_article(form, request.user)
        return redirect('article_list')
    return render(request, 'board/article_form.html', {'form': form, 'editing': article is not None})


def serialize(article):
    return {'id': article.pk, 'title': article.title, 'content': article.content,
            'author': article.author.user.username, 'created_at': article.create_time.isoformat()}


def api_error(message, status):
    return Response({'error': message}, status=status)


@api_view(['GET', 'POST'])
@parser_classes([JSONParser])
def articles_api(request):
    """Читайте статьи или создайте публикацию с полями title и content."""
    return article_response(request)


@api_view(['GET', 'PUT', 'PATCH'])
@parser_classes([JSONParser])
def article_api(request, pk):
    """Читайте статью или редактируйте свою публикацию."""
    return article_response(request, pk)


def article_response(request, pk=None):
    article = None
    if pk is not None:
        article = Post.objects.select_related('author__user').filter(pk=pk).first()
        if article is None:
            return api_error('Статья не найдена.', 404)
    if request.method == 'GET':
        if article is not None:
            return Response(serialize(article))
        posts = Post.objects.select_related('author__user').order_by('-create_time', '-pk')
        return Response({'articles': [serialize(post) for post in posts]})
    if not request.user.is_authenticated:
        return api_error('Необходимо войти в аккаунт.', 401)
    if article and article.author.user_id != request.user.pk:
        return api_error('Можно редактировать только свои публикации.', 403)
    if request.content_type != 'application/json':
        return api_error('Ожидается Content-Type: application/json.', 415)
    try:
        data = json.loads(request.body)
    except (ValueError, UnicodeDecodeError):
        return api_error('Некорректный JSON.', 400)
    if not isinstance(data, dict):
        return api_error('Ожидается JSON-объект.', 400)
    if set(data) - {'title', 'content'}:
        return api_error('Допустимые поля: title, content.', 400)
    if any(not isinstance(value, str) for value in data.values()):
        return api_error('Заголовок и текст должны быть строками.', 400)
    if request.method == 'PATCH':
        data = {'title': article.title, 'content': article.content, **data}
    form = ArticleForm(data, instance=article)
    if not form.is_valid():
        return Response({'errors': form.errors.get_json_data()}, status=400)
    saved = save_article(form, request.user)
    return Response(serialize(saved), status=201 if request.method == 'POST' else 200)
