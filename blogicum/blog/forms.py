from django import forms
from django.contrib.auth import get_user_model
from django.utils import timezone

from .models import Comment, Post


class PostForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['pub_date'].required = False

    def clean_pub_date(self):
        pub_date = self.cleaned_data.get('pub_date')

        if pub_date is None:
            return timezone.now()

        if self.instance.pk:
            original_date = self.instance.pub_date
            if (
                pub_date.replace(second=0, microsecond=0)
                == original_date.replace(second=0, microsecond=0)
            ):
                return original_date

        current_minute = timezone.now().replace(second=0, microsecond=0)

        if pub_date < current_minute:
            raise forms.ValidationError(
                'Дата публикации не может быть в прошлом.'
            )

        return pub_date

    class Meta:
        model = Post
        fields = ('title', 'text', 'pub_date', 'category', 'location', 'image',
                  'is_published')
        widgets = {
            'pub_date': forms.DateTimeInput(
                format='%Y-%m-%dT%H:%M', attrs={'type': 'datetime-local'},
            ),
        }


class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ('text',)


class ProfileForm(forms.ModelForm):
    class Meta:
        model = get_user_model()
        fields = ('first_name', 'last_name', 'username', 'email')
