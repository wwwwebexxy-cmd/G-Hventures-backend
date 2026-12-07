from django.contrib.admin.apps import AdminConfig


class GHVenturesAdminConfig(AdminConfig):
    default_site = "content.admin.GHVenturesAdminSite"
