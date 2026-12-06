from django.conf import settings
from django.contrib import admin
from django.urls import include, path, re_path
from django.views.static import serve
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView


def anexo(request, path):
    return serve(request, path, document_root=settings.MEDIA_ROOT)


urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/v1/auth/", include("contas.urls")),
    path("api/v1/", include("pedidos.urls")),
    path("api/v1/", include("contas.urls_equipas")),
    path("api/v1/", include("requisitos.urls")),
    path("api/v1/", include("backlog.urls")),
    path("api/v1/", include("roadmap.urls")),
    path("api/v1/", include("colaboracao.urls")),
    path("api/v1/", include("integracao_github.urls")),
    path("api/v1/", include("metricas.urls")),
    path("api/v1/schema", SpectacularAPIView.as_view(), name="schema"),
    path("api/v1/docs", SpectacularSwaggerView.as_view(url_name="schema"), name="docs"),
    # Anexos dos pedidos. O static() do Django só os serve com DEBUG ligado; em produção também
    # têm de abrir, e não há outro servidor de ficheiros à frente do back-end.
    re_path(r"^media/(?P<path>.*)$", anexo),
]
