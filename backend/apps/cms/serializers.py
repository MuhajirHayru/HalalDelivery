from rest_framework import serializers
from .models import Page, PageSection


class PageSectionSerializer(serializers.ModelSerializer):
    class Meta:
        model = PageSection
        fields = ('id', 'page', 'title', 'content', 'section_type', 'sort_order', 'is_active', 'created_at', 'updated_at')
        read_only_fields = ('id', 'created_at', 'updated_at')


class PageSerializer(serializers.ModelSerializer):
    sections = PageSectionSerializer(many=True, read_only=True)

    class Meta:
        model = Page
        fields = ('id', 'title', 'slug', 'description', 'is_active', 'seo_title', 'seo_description', 'seo_keywords', 'sections', 'created_at', 'updated_at')
        read_only_fields = ('id', 'created_at', 'updated_at')
