from django.urls import path, include
from .views import PostViewSet, LikeToggleView, CommentListCreateView, CommentDeleteView
from rest_framework.routers import DefaultRouter

router = DefaultRouter()
router.register("posts", PostViewSet)

urlpatterns = [
    path("", include(router.urls)),
    path("posts/<int:post_id>/like-toggle/", LikeToggleView.as_view()),
    path("posts/<int:post_id>/comments/", CommentListCreateView.as_view()),
    path("posts/<int:post_id>/comments/", CommentListCreateView.as_view()),
    path("comments/<int:pk>/delete/", CommentDeleteView.as_view()),
]

