from django.urls import path
from .views import index, news, bullet, resp, edit_post
from django.contrib.auth.views import LoginView, LogoutView

urlpatterns = [
    path('', index, name='board_index'),
    path('news/', news, name='board_news'),
    path('bullet/', bullet, name='board_bullet'),
    path('resp/', resp, name='board_resp'),
    path('create/', edit_post, name='post_create'),
    path('edit/<int:pk>/', edit_post, name='post_edit'),
    path('login/', LoginView.as_view(template_name='board/login.html'), name='login'),
    path('logout/', LogoutView.as_view(), name='logout'),
]
