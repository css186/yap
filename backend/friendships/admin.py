from django.contrib import admin
from friendships.api.models import Friendship

@admin.register(Friendship)
class FriendshipAdmin(admin.ModelAdmin):
    date_hierarchy = "created_at"
    list_display = (
        "id",
        "from_user",
        "to_user",
        "created_at",
    )