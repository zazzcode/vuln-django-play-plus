"""vuln_django URL Configuration

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/2.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import include, path
from vuln_django import views
from workspaces.manage import overview

urlpatterns = [
    path('', views.redirect_to_polls, name="index"),
    path('accounts/', include('accounts.urls')),
    path('workspaces/', include('workspaces.urls')),
    path('discussion/', include('discussion.urls')),
    path('reports/', include('reports.urls')),
    path('library/', include('library.urls')),
    path('integrations/', include('integrations.urls')),
    path('results/', include('results.urls')),
    path('api/', include('api.urls')),
    path('polls/', include('polls.urls')),
    path('admin/', admin.site.urls),
    path('manage/overview/', overview, name='manage_overview'),
]
