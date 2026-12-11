from datetime import timedelta
from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from .forms import PostForm
from .models import Author, Post, Response


def index(request):
    return render(request, 'board/index.html')


def news(request):
    return render(request, 'board/news.html', {'posts': Post.objects.filter(post_type='news')})


def bullet(request):
    return render(request, 'board/bullet.html', {'posts': Post.objects.filter(post_type='bullet')})


def resp(request):
    return render(request, 'board/resp.html', {'responses': Response.objects.select_related('post', 'user')})


@login_required
def edit_post(request, pk=None):
    post = get_object_or_404(Post, pk=pk) if pk else None
    if post and post.author.user_id != request.user.id:
        return HttpResponseForbidden('Можно редактировать только свои публикации.')

    form = PostForm(request.POST if request.method == 'POST' else None, instance=post)
    if request.method == 'POST' and form.is_valid():
        # Не более четырёх новых публикаций за последние сутки.
        since = timezone.now() - timedelta(days=1)
        if not post and Post.objects.filter(author__user=request.user, create_time__gte=since).count() >= 4:
            form.add_error(None, 'Лимит: не более 4 публикаций в сутки.')
        else:
            publication = form.save(commit=False)
            if not post:
                publication.author, _ = Author.objects.get_or_create(user=request.user)
            publication.save()
            form.save_m2m()
            return redirect('board_news' if publication.post_type == 'news' else 'board_bullet')
    return render(request, 'board/post_form.html', {'form': form, 'editing': post is not None})
