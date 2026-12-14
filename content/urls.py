from django.urls import path
from rest_framework.routers import DefaultRouter

from .admin_api import (
    AdminBannerViewSet,
    AdminCategoryViewSet,
    AdminCustomerReviewViewSet,
    AdminPartnerBrandViewSet,
    AdminServiceCardViewSet,
    AdminSiteSectionViewSet,
    AdminSiteViewSet,
    AdminSubcategoryViewSet,
    admin_login,
    admin_logout,
    admin_session,
    csrf_token,
)
from .views import SiteViewSet


router = DefaultRouter()
router.register("sites", SiteViewSet, basename="site")
router.register("admin/sites", AdminSiteViewSet, basename="admin-site")
router.register("admin/categories", AdminCategoryViewSet, basename="admin-category")
router.register("admin/subcategories", AdminSubcategoryViewSet, basename="admin-subcategory")
router.register("admin/services", AdminServiceCardViewSet, basename="admin-service")
router.register("admin/banners", AdminBannerViewSet, basename="admin-banner")
router.register("admin/sections", AdminSiteSectionViewSet, basename="admin-section")
router.register("admin/partners", AdminPartnerBrandViewSet, basename="admin-partner")
router.register("admin/reviews", AdminCustomerReviewViewSet, basename="admin-review")

urlpatterns = [
    *router.urls,
    path("admin/auth/csrf/", csrf_token, name="admin-csrf"),
    path("admin/auth/session/", admin_session, name="admin-session"),
    path("admin/auth/login/", admin_login, name="admin-login"),
    path("admin/auth/logout/", admin_logout, name="admin-logout"),
]
