from django import forms
from .models import Post


class PostForm(forms.ModelForm):
    # Одна форма подходит и для создания, и для редактирования.
    class Meta:
        model = Post
        fields = ['title', 'post_type', 'content', 'category']
        widgets = {'category': forms.CheckboxSelectMultiple}

    def clean_title(self):
        title = self.cleaned_data['title']
        if len(title) < 5:
            raise forms.ValidationError('Слишком короткое название (минимум 5 символов).')
        return title


class ArticleForm(PostForm):
    class Meta:
        model = Post
        fields = ['title', 'content']
        widgets = {'content': forms.Textarea(attrs={'rows': 12})}
