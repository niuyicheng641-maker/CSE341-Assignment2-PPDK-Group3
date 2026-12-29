from pathlib import Path
from django.http import HttpResponse
from django.urls import re_path
from django.views.decorators.cache import never_cache
from django.views.static import serve
from .urls import urlpatterns as api_routes

root = Path(__file__).resolve().parents[2] / 'frontend' / 'dist'


@never_cache
def shell(request):
    html = (root / 'index.html').read_text(encoding='utf-8')
    return HttpResponse(html.replace('<title>', '<title>Garden V2 | ', 1))


urlpatterns = [*api_routes,
    re_path(r'^(?P<path>member4-sw\.js)$', serve, {'document_root': root}),
    re_path(r'^assets/(?P<path>.+)$', serve, {'document_root': root / 'assets'}),
    re_path(r'^(?:login|avatars|home|activities(?:/counting)?|progress/(?:me|demo)|dashboard(?:/learner/[0-9]+)?)?/?$', shell)]
