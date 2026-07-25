from django.contrib import admin
from .models import Page, PageSection


@admin.register(Page)
class PageAdmin(admin.ModelAdmin):
    list_display = ('title', 'slug', 'is_active', 'created_at')
    list_filter = ('is_active', 'created_at')
    search_fields = ('title', 'slug', 'description')
    readonly_fields = ('created_at', 'updated_at')


@admin.register(PageSection)
class PageSectionAdmin(admin.ModelAdmin):
    list_display = ('page', 'title', 'section_type', 'sort_order', 'is_active')
    list_filter = ('section_type', 'is_active')
    search_fields = ('page__title', 'title', 'content')
    raw_id_fields = ('page',)
