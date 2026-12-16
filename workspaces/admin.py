from django.contrib import admin

from .models import Ballot, Membership, Option, Survey, Workspace

admin.site.register((Workspace, Membership, Survey, Option, Ballot))
