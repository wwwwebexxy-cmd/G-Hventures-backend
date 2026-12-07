from django.db.models import Prefetch
from rest_framework.permissions import AllowAny
from rest_framework.viewsets import ReadOnlyModelViewSet

from .models import Category, PartnerBrand, ServiceCard, Site, SiteSection, Subcategory
from .serializers import SiteSerializer


class SiteViewSet(ReadOnlyModelViewSet):
    serializer_class = SiteSerializer
    permission_classes = (AllowAny,)
    authentication_classes = ()
    lookup_field = "slug"
    http_method_names = ("get", "head", "options")

    def get_queryset(self):
        active_services = ServiceCard.objects.filter(is_active=True).order_by("sort_order", "title")
        active_subcategories = (
            Subcategory.objects.filter(is_active=True)
            .order_by("sort_order", "name")
            .prefetch_related(Prefetch("services", queryset=active_services))
        )
        active_categories = (
            Category.objects.filter(is_active=True)
            .order_by("sort_order", "name")
            .prefetch_related(Prefetch("subcategories", queryset=active_subcategories))
        )
        return (
            Site.objects.filter(is_published=True)
            .order_by("sort_order", "name")
            .prefetch_related(
                Prefetch("categories", queryset=active_categories),
                Prefetch(
                    "sections",
                    queryset=SiteSection.objects.filter(is_active=True).order_by("sort_order", "title"),
                ),
                Prefetch(
                    "partner_brands",
                    queryset=PartnerBrand.objects.filter(is_active=True).order_by("sort_order", "name"),
                ),
            )
        )
