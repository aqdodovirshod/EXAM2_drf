from rest_framework import generics, permissions, status, filters, viewsets
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.exceptions import PermissionDenied
from rest_framework.permissions import IsAuthenticated
from django.utils.decorators import method_decorator
from django.views.decorators.cache import cache_page
from drf_yasg.utils import swagger_auto_schema
from rest_framework.pagination import PageNumberPagination
from .serializers import PostSerializer, PostCreateUpdateSerializer, CommentSerializer
from .models import Post, Like, Comment
from .permissions import IsOwner


class PostsPagination(PageNumberPagination):
    page_size = 10
    page_size_query_param = "size"
    max_page_size = 50

class PostViewSet(viewsets.ModelViewSet):
    queryset = Post.objects.filter(is_deleted=False).select_related("author")
    pagination_class = PostsPagination
    filter_backends = [filters.SearchFilter]
    search_fields = ["caption"]

    def get_permissions(self):
        if self.action in ["update", "partial_update", "destroy"]:
            return [IsAuthenticated(), IsOwner()]
        elif self.action in ["create"]:
            return [IsAuthenticated()]
        return [permissions.AllowAny()]

    def get_serializer_class(self):
        if self.action in ["create", "update", "partial_update"]:
            return PostCreateUpdateSerializer
        return PostSerializer

    def perform_create(self, serializer):
        serializer.save(author=self.request.user)

    def destroy(self, request, *args, **kwargs):
        post = self.get_object()
        post.is_deleted = True
        post.save(update_fields=["is_deleted"])
        return Response(status=status.HTTP_204_NO_CONTENT)

    @method_decorator(cache_page(60))
    @swagger_auto_schema(responses={200: PostSerializer(many=True)})
    def list(self, request, *args, **kwargs):
        return super().list(request, *args, **kwargs)

    @method_decorator(cache_page(60))
    @swagger_auto_schema(responses={200: PostSerializer})
    def retrieve(self, request, *args, **kwargs):
        return super().retrieve(request, *args, **kwargs)


class LikeToggleView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    @swagger_auto_schema(
        responses={200: "Unliked", 201: "Liked", 404: "Post not found"}
    )
    def post(self, request, post_id):
        post = Post.objects.filter(id=post_id, is_deleted=False).first()
        if not post:
            return Response({"detail": "Post not found"}, status=status.HTTP_404_NOT_FOUND)

        like = Like.objects.filter(user=request.user, post=post).first()
        if like:
            like.delete()
            return Response({"detail": "Unliked"}, status=status.HTTP_200_OK)
        Like.objects.create(user=request.user, post=post)
        return Response({"detail": "Liked"}, status=status.HTTP_201_CREATED)


class CommentListCreateView(generics.ListCreateAPIView):
    serializer_class = CommentSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]
    pagination_class = PostsPagination

    def get_queryset(self):
        post_id = self.kwargs["post_id"]
        return Comment.objects.filter(post_id=post_id).select_related("author")

    def perform_create(self, serializer):
        post_id = self.kwargs["post_id"]
        post = Post.objects.filter(id=post_id, is_deleted=False).first()
        if not post:
            raise PermissionDenied("Post not found or deleted")
        serializer.save(author=self.request.user, post=post)

    @swagger_auto_schema(responses={200: CommentSerializer(many=True)})
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)

    @swagger_auto_schema(
        request_body=CommentSerializer,
        responses={201: CommentSerializer}
    )
    def post(self, request, *args, **kwargs):
        return super().post(request, *args, **kwargs)


class CommentDeleteView(generics.DestroyAPIView):
    serializer_class = CommentSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Comment.objects.all()

    @swagger_auto_schema(responses={204: "Deleted", 403: "Forbidden"})
    def delete(self, request, *args, **kwargs):
        return super().delete(request, *args, **kwargs)

    def perform_destroy(self, instance):
        if instance.author == self.request.user or self.request.user.is_staff:
            instance.delete()
        else:
            raise PermissionDenied("You cannot delete this comment")