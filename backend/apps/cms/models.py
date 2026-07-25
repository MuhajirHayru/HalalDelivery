from django.db import models
from django.utils import timezone
from core.base import BaseModel


class Page(models.Model):
    title = models.CharField(max_length=255)
    slug = models.SlugField(max_length=255, unique=True)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    seo_title = models.CharField(max_length=255, blank=True)
    seo_description = models.TextField(blank=True)
    seo_keywords = models.CharField(max_length=255, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'cms_page'
        ordering = ['title']

    def __str__(self):
        return self.title


class PageSection(models.Model):
    SECTION_TYPE_CHOICES = (
        ('HERO', 'Hero'),
        ('TEXT', 'Text'),
        ('IMAGE', 'Image'),
        ('CUSTOM', 'Custom'),
    )
    page = models.ForeignKey(Page, on_delete=models.CASCADE, related_name='sections')
    title = models.CharField(max_length=255, blank=True)
    content = models.TextField(blank=True)
    section_type = models.CharField(max_length=20, choices=SECTION_TYPE_CHOICES, default='TEXT')
    sort_order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'cms_page_section'
        ordering = ['sort_order']

    def __str__(self):
        return f'{self.page.title} - {self.title}'
