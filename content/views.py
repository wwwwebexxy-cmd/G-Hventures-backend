from django.db.models import Prefetch
from rest_framework.permissions import AllowAny
from rest_framework.viewsets import ReadOnlyModelViewSet

from .models import Banner, Category, CustomerReview, PartnerBrand, ServiceCard, Site, SiteSection, Subcategory
from .serializers import SiteSerializer


class SiteViewSet(ReadOnlyModelViewSet):
    serializer_class = SiteSerializer
    permission_classes = (AllowAny,)
    authentication_classes = ()
    lookup_field = "slug"
    http_method_names = ("get", "head", "options")

    def get_queryset(self):
        active_services = ServiceCard.objects.filter(is_active=True).order_by("sort_order", "title")
        active_banners = Banner.objects.filter(is_active=True).order_by("sort_order", "id")
        active_subcategories = (
            Subcategory.objects.filter(is_active=True)
            .order_by("sort_order", "name")
            .prefetch_related(Prefetch("services", queryset=active_services))
        )
        active_categories = (
            Category.objects.filter(is_active=True)
            .order_by("sort_order", "name")
            .prefetch_related(
                Prefetch("subcategories", queryset=active_subcategories, to_attr="all_subcategories"),
                Prefetch("banners", queryset=active_banners.exclude(placement=Banner.Placement.PROMO), to_attr="active_banners"),
            )
        )
        return (
            Site.objects.filter(is_published=True)
            .order_by("sort_order", "name")
            .prefetch_related(
                Prefetch("categories", queryset=active_categories),
                Prefetch(
                    "banners",
                    queryset=active_banners.filter(show_on_homepage=True, category__isnull=True, placement=Banner.Placement.HERO),
                    to_attr="homepage_banners",
                ),
                Prefetch(
                    "banners",
                    queryset=active_banners.filter(show_on_homepage=True, placement=Banner.Placement.PROMO),
                    to_attr="promotional_banners",
                ),
                Prefetch(
                    "sections",
                    queryset=SiteSection.objects.filter(is_active=True).order_by("sort_order", "title"),
                ),
                Prefetch(
                    "partner_brands",
                    queryset=PartnerBrand.objects.filter(is_active=True).order_by("sort_order", "name"),
                ),
                Prefetch(
                    "customer_reviews",
                    queryset=CustomerReview.objects.filter(is_active=True).order_by("sort_order", "id"),
                ),
            )
        )
