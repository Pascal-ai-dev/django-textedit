from django.shortcuts import render

from .forms import ArticleForm


def demo_form(request):
    success = False
    if request.method == 'POST':
        form = ArticleForm(request.POST)
        if form.is_valid():
            form.save()
            success = True
            form = ArticleForm()
    else:
        form = ArticleForm()

    return render(request, 'app_main/demo_form.html', {
        'form': form,
        'success': success,
    })
