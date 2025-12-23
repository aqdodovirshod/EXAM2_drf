from django.contrib import admin
from .models import Post, Like, Comment


@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = ("id", "author", "caption", "is_deleted", "created_at", "updated_at")
    search_fields = ("caption", "author__username")
    list_filter = ("is_deleted", "created_at")
    ordering = ("-created_at",)


@admin.register(Like)
class LikeAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "post")
    search_fields = ("user__username", "post__caption")
    list_filter = ("user",)


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ("id", "author", "post", "text", "created_at")
    search_fields = ("text", "author__username", "post__caption")
    list_filter = ("created_at", "author")
    ordering = ("-created_at",)