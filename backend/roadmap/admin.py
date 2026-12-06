from django.contrib import admin

from .models import LinkPartilha, Milestone, Release

admin.site.register(Release)
admin.site.register(Milestone)
admin.site.register(LinkPartilha)
