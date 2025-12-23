from rest_framework import generics, permissions, status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.exceptions import ValidationError
from drf_yasg.utils import swagger_auto_schema
from accounts.models import CustomUser
from relations.models import Follow
from api.models import Post
from api.serializers import PostSerializer
from .serializers import UserMiniSerializer
from api.views import PostsPagination
from rest_framework.permissions import IsAuthenticated


class FollowToggleView(APIView):
    permission_classes = [IsAuthenticated]

    @swagger_auto_schema(responses={200: "Unfollowed", 201: "Followed", 400: "Cannot follow yourself"})
    def post(self, request, id):
        if request.user.id == id:
            raise ValidationError("You cannot follow yourself")

        relation = Follow.objects.filter(follower=request.user, following_id=id).first()
        if relation:
            relation.delete()
            return Response({"detail": "Unfollowed"}, status=status.HTTP_200_OK)
        Follow.objects.create(follower=request.user, following_id=id)
        return Response({"detail": "Followed"}, status=status.HTTP_201_CREATED)


class FollowersListView(generics.ListAPIView):
    serializer_class = UserMiniSerializer
    permission_classes = [permissions.AllowAny]
    pagination_class = PostsPagination

    @swagger_auto_schema(responses={200: UserMiniSerializer(many=True)})
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)

    def get_queryset(self):
        user_id = self.kwargs["id"]
        return CustomUser.objects.filter(following_relations__following_id=user_id).distinct()


class FollowingListView(generics.ListAPIView):
    serializer_class = UserMiniSerializer
    permission_classes = [permissions.AllowAny]
    pagination_class = PostsPagination

    @swagger_auto_schema(responses={200: UserMiniSerializer(many=True)})
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)

    def get_queryset(self):
        user_id = self.kwargs["id"]
        return CustomUser.objects.filter(followers_relations__follower_id=user_id).distinct()


class FollowingsFeedView(generics.ListAPIView):
    serializer_class = PostSerializer
    permission_classes = [permissions.IsAuthenticated]
    pagination_class = PostsPagination

    @swagger_auto_schema(responses={200: PostSerializer(many=True)})
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)

    def get_queryset(self):
        following_ids = Follow.objects.filter(follower=self.request.user).values_list("following_id", flat=True)
        return (
            Post.objects.filter(
                author_id__in=following_ids,
                is_deleted=False,
            )
            .select_related("author")
            .order_by("-created_at")
        )


class FollowersFeedView(generics.ListAPIView):
    """
    Feed of posts authored by users who follow the current authenticated user.
    """

    serializer_class = PostSerializer
    permission_classes = [permissions.IsAuthenticated]
    pagination_class = PostsPagination

    @swagger_auto_schema(responses={200: PostSerializer(many=True)})
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)

    def get_queryset(self):
        # Users who follow the current user
        follower_ids = Follow.objects.filter(
            following=self.request.user
        ).values_list("follower_id", flat=True)

        return (
            Post.objects.filter(
                author_id__in=follower_ids,
                is_deleted=False,
            )
            .select_related("author")
            .order_by("-created_at")
        )
        