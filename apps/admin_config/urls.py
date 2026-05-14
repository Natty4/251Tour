"""Admin config URL patterns."""
from django.urls import path
from .admin import SYSAdminSite

from .views import AdminSettingsView, AccessLevelListView, AccessLevelDetailView

urlpatterns = [
    path("settings/", AdminSettingsView.as_view(), name="admin-settings"),
    path("access-levels/", AccessLevelListView.as_view(), name="access-levels"),
    path("access-levels/<int:pk>/", AccessLevelDetailView.as_view(), name="access-level-detail"),
]
