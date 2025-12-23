from rest_framework import serializers
from .models import CustomUser
from api.serializers import PostSerializer



class UserSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)

    class Meta:
        model = CustomUser
        fields = ["id", "username", "password", "bio", "avatar"]

    def create(self, validated_data):
        user = CustomUser(
            username=validated_data["username"],
            bio=validated_data.get("bio", None),
            avatar=validated_data.get("avatar", None),
        )
        user.set_password(validated_data["password"])
        user.save()
        return user

    def update(self, instance, validated_data):
        instance.bio = validated_data.get("bio", instance.bio)
        instance.avatar = validated_data.get("avatar", instance.avatar)

        password = validated_data.get("password", None)
        if password:
            instance.set_password(password)

        instance.save()
        return instance


class ProfileSerializer(serializers.ModelSerializer):
    posts_count = serializers.SerializerMethodField()
    followers_count = serializers.SerializerMethodField()
    following_count = serializers.SerializerMethodField()
    posts = serializers.SerializerMethodField()  

    class Meta:
        model = CustomUser
        fields = [
            "id", "username", "avatar", "bio",
            "posts_count", "followers_count", "following_count",
            "posts"   
        ]

    def get_posts_count(self, obj):
        return obj.posts.filter(is_deleted=False).count()

    def get_followers_count(self, obj):
        return obj.followers_relations.count()

    def get_following_count(self, obj):
        return obj.following_relations.count()

    def get_posts(self, obj):
        posts = obj.posts.filter(is_deleted=False).order_by("-created_at")
        return PostSerializer(posts, many=True).data



class ProfileUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = CustomUser
        fields = ["avatar", "bio"]