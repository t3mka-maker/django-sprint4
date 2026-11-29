"""Регистрация моделей блога в панели администратора."""

from django.contrib import admin

from .models import Category, Comment, Location, Post

admin.site.register([Category, Comment, Location, Post])
