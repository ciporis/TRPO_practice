from django.contrib import admin
from django.urls import path, include
from django.views.generic import RedirectView
from board_app.articles import article_list, article_edit, articles_api, article_api

urlpatterns = [
    path('', RedirectView.as_view(pattern_name='article_list', permanent=False)),
    path('articles', article_list, name='article_list'),
    path('articles/create', article_edit, name='article_create'),
    path('articles/<int:pk>/edit', article_edit, name='article_edit'),
    path('api/articles', articles_api, name='articles_api'),
    path('api/articles/<int:pk>', article_api, name='article_api'),
    path('api-auth/', include('rest_framework.urls')),
    path('admin/', admin.site.urls),
    path('board/', include('board_app.urls')),
]
