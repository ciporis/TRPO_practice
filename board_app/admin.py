from django.contrib import admin

from .models import Author, Category, Post, Response

admin.site.register([Author, Category, Post, Response])
