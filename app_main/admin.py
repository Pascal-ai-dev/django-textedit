from django.contrib import admin

from textedit.widgets import AdminTextEditWidget

from .models import Article


class ArticleAdmin(admin.ModelAdmin):
    formfield_overrides = {
        # Use AdminTextEditWidget for RichTextField in admin
    }

    def formfield_for_dbfield(self, db_field, request, **kwargs):
        if db_field.name == 'content':
            kwargs['widget'] = AdminTextEditWidget
        return super().formfield_for_dbfield(db_field, request, **kwargs)


admin.site.register(Article, ArticleAdmin)
