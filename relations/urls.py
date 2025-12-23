from django.urls import path, include
from .views import (
    FollowToggleView,
    FollowersListView,
    FollowingListView,
    FollowingsFeedView,
    FollowersFeedView,
)

urlpatterns = [
    path("users/<int:id>/follow-toggle/", FollowToggleView.as_view()),
    path("users/<int:id>/followers/", FollowersListView.as_view()),
    path("users/<int:id>/following/", FollowingListView.as_view()),
    path("posts/followings/", FollowingsFeedView.as_view()),
    path("posts/followers/", FollowersFeedView.as_view()),
]

