
from django.contrib import admin
from django.urls import path, include
from boxes import views

urlpatterns = [
    path("", views.home, name="home"),
    path("admin/", admin.site.urls),
    path("api/", include("boxes.urls")),
]
