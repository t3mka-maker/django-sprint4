from datetime import timedelta

import pytest
from django.contrib.auth import get_user_model
from django.test import Client, override_settings
from django.urls import reverse
from django.utils import timezone

from blog.models import Category, Comment, Post

pytestmark = pytest.mark.django_db


@pytest.fixture
def edge_data():
    owner = get_user_model().objects.create_user('edge_owner')
    stranger = get_user_model().objects.create_user('edge_stranger')
    category = Category.objects.create(title='Категория', slug='edge')
    post = Post.objects.create(
        title='Проверка', text='Текст', author=owner, category=category,
        pub_date=timezone.now() - timedelta(minutes=1),
    )
    return owner, stranger, post


def test_post_author_cannot_be_forged(client, edge_data):
    owner, stranger, post = edge_data
    client.force_login(owner)
    data = {
        'title': 'Моя запись', 'text': 'Текст',
        'pub_date': timezone.now().strftime('%Y-%m-%dT%H:%M'),
        'category': post.category_id, 'author': stranger.pk,
    }
    response = client.post(reverse('blog:create_post'), data)
    assert response.status_code == 302
    assert Post.objects.get(title='Моя запись').author == owner


def test_get_delete_preserves_post(client, edge_data):
    owner, _, post = edge_data
    client.force_login(owner)
    response = client.get(reverse('blog:delete_post', args=[post.pk]))
    assert response.status_code == 200
    assert Post.objects.filter(pk=post.pk).exists()


def test_other_user_cannot_delete_post(client, edge_data):
    _, stranger, post = edge_data
    client.force_login(stranger)
    response = client.post(reverse('blog:delete_post', args=[post.pk]))
    assert response.status_code == 302
    assert Post.objects.filter(pk=post.pk).exists()


def test_bad_comment_stays_visible_with_errors(client, edge_data):
    owner, _, post = edge_data
    client.force_login(owner)
    response = client.post(reverse('blog:add_comment', args=[post.pk]), {
        'text': '   ',
    })
    assert response.status_code == 200
    assert response.context['form'].errors
    assert post.comments.count() == 0


def test_comment_requires_post_and_checks_parent(client, edge_data):
    owner, _, post = edge_data
    client.force_login(owner)
    assert client.get(reverse('blog:add_comment', args=[post.pk])).status_code == 405
    comment = Comment.objects.create(post=post, author=owner, text='Комментарий')
    response = client.post(reverse('blog:edit_comment', args=[
        post.pk + 1, comment.pk,
    ]), {'text': 'Подмена'})
    assert response.status_code == 404
    comment.refresh_from_db()
    assert comment.text == 'Комментарий'


def test_logout_get_keeps_session_and_post_logs_out(edge_data):
    owner, _, _ = edge_data
    client = Client(enforce_csrf_checks=True)
    client.force_login(owner)
    response = client.get(reverse('logout'))
    assert response.status_code == 405
    assert '_auth_user_id' in client.session
    assert client.get(reverse('blog:index')).status_code == 200
    assert client.post(reverse('logout')).status_code == 403
    token = client.cookies['csrftoken'].value
    assert client.post(reverse('logout'), {
        'csrfmiddlewaretoken': token,
    }).status_code == 200
    assert '_auth_user_id' not in client.session


def test_profile_username_edit_is_not_reserved(client):
    user = get_user_model().objects.create_user('edit')
    response = client.get(reverse('blog:profile', args=[user.username]))
    assert response.status_code == 200
    assert response.context['profile'] == user


def test_real_csrf_rejection_uses_custom_page(edge_data):
    owner, _, _ = edge_data
    client = Client(enforce_csrf_checks=True)
    client.force_login(owner)
    response = client.post(reverse('blog:create_post'), {})
    assert response.status_code == 403
    assert 'pages/403csrf.html' in [t.name for t in response.templates]


@override_settings(DEBUG=False)
def test_500_handler_returns_error_status(client):
    from pages.views import server_error
    from django.test import RequestFactory
    response = server_error(RequestFactory().get('/'))
    assert response.status_code == 500
