from django.contrib import admin
from .models import Review, ReviewImage, ReviewReply


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ('user', 'restaurant', 'rating', 'is_verified_purchase', 'is_hidden', 'created_at')
    list_filter = ('rating', 'is_verified_purchase', 'is_hidden', 'created_at')
    search_fields = ('user__email', 'restaurant__name', 'comment')
    readonly_fields = ('created_at', 'updated_at')


@admin.register(ReviewImage)
class ReviewImageAdmin(admin.ModelAdmin):
    list_display = ('review', 'sort_order', 'created_at')
    list_filter = ('created_at',)
    search_fields = ('review__user__email',)


@admin.register(ReviewReply)
class ReviewReplyAdmin(admin.ModelAdmin):
    list_display = ('review', 'user', 'is_owner', 'created_at')
    list_filter = ('is_owner', 'created_at')
    search_fields = ('review__user__email', 'user__email', 'comment')
