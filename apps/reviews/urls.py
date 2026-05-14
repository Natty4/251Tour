"""Review URL patterns."""
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import ReviewViewSet, ReviewModerationView

router = DefaultRouter()
router.register(r'', ReviewViewSet, basename='review')

urlpatterns = [
    path('moderate/', ReviewModerationView.as_view(), name='review-moderate'),
    path('', include(router.urls)),
]