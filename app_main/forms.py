from django import forms

from textedit.forms import TextEditFormField

from .models import Article


class ArticleForm(forms.ModelForm):
    content = TextEditFormField()

    class Meta:
        model = Article
        fields = ['title', 'content']
