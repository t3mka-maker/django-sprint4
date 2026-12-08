"""Регистрация моделей блога в панели администратора."""

from django.contrib import admin

from .models import Category, Comment, Location, Post


@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = (
        'title',
        'author',
        'category',
        'location',
        'pub_date',
        'is_published',
    )
    list_editable = ('is_published',)
    list_per_page = 10
    list_filter = ('author',)
    actions = ('hide_posts',)

    @admin.action(description='Скрыть выбранные')
    def hide_posts(self, request, queryset):
        queryset.update(is_published=False)


admin.site.register([Category, Comment, Location])
