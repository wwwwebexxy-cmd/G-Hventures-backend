from rest_framework import serializers

from .models import Banner, Category, CustomerReview, PartnerBrand, ServiceCard, Site, SiteSection, Subcategory


class AbsoluteImageUrlMixin:
    def absolute_image_url(self, image):
        if not image:
            return None
        url = image.url
        request = self.context.get("request")
        return request.build_absolute_uri(url) if request else url


class ServiceCardSerializer(AbsoluteImageUrlMixin, serializers.ModelSerializer):
    image_url = serializers.SerializerMethodField()

    class Meta:
        model = ServiceCard
        fields = (
            "id",
            "title",
            "slug",
            "description",
            "detail_points",
            "price",
            "image_url",
            "image_alt",
            "whatsapp_message",
            "is_featured",
        )

    def get_image_url(self, obj):
        return self.absolute_image_url(obj.image)


class SubcategorySerializer(AbsoluteImageUrlMixin, serializers.ModelSerializer):
    image_url = serializers.SerializerMethodField()
    services = ServiceCardSerializer(many=True, read_only=True)
    children = serializers.SerializerMethodField()

    class Meta:
        model = Subcategory
        fields = ("id", "name", "slug", "description", "image_url", "image_alt", "children", "services")

    def get_image_url(self, obj):
        return self.absolute_image_url(obj.image)

    def get_children(self, obj):
        children_by_parent = self.context.get("subcategory_children", {})
        children = children_by_parent.get(obj.pk, [])
        return SubcategorySerializer(children, many=True, context=self.context).data


class BannerSerializer(AbsoluteImageUrlMixin, serializers.ModelSerializer):
    image_url = serializers.SerializerMethodField()
    category_slug = serializers.SlugField(source="category.slug", read_only=True, allow_null=True)

    class Meta:
        model = Banner
        fields = (
            "id",
            "title",
            "body",
            "image_url",
            "image_alt",
            "category_slug",
            "button_label",
            "button_url",
            "sort_order",
        )

    def get_image_url(self, obj):
        return self.absolute_image_url(obj.image)


class CategorySerializer(AbsoluteImageUrlMixin, serializers.ModelSerializer):
    image_url = serializers.SerializerMethodField()
    subcategories = serializers.SerializerMethodField()
    banners = serializers.SerializerMethodField()

    class Meta:
        model = Category
        fields = (
            "id",
            "name",
            "slug",
            "description",
            "hero_title",
            "hero_copy",
            "image_url",
            "image_alt",
            "icon_key",
            "subcategories",
            "banners",
        )

    def get_image_url(self, obj):
        return self.absolute_image_url(obj.image)

    def get_subcategories(self, obj):
        nodes = getattr(obj, "all_subcategories", None)
        if nodes is None:
            nodes = list(obj.subcategories.filter(is_active=True).order_by("sort_order", "name"))
        children_by_parent = {}
        for node in nodes:
            children_by_parent.setdefault(node.parent_id, []).append(node)
        context = {**self.context, "subcategory_children": children_by_parent}
        return SubcategorySerializer(children_by_parent.get(None, []), many=True, context=context).data

    def get_banners(self, obj):
        banners = getattr(obj, "active_banners", None)
        if banners is None:
            banners = obj.banners.filter(is_active=True).exclude(placement=Banner.Placement.PROMO).order_by("sort_order", "id")
        return BannerSerializer(banners, many=True, context=self.context).data


class SiteSectionSerializer(AbsoluteImageUrlMixin, serializers.ModelSerializer):
    image_url = serializers.SerializerMethodField()

    class Meta:
        model = SiteSection
        fields = ("id", "section_key", "title", "body", "image_url", "image_alt")

    def get_image_url(self, obj):
        return self.absolute_image_url(obj.image)


class PartnerBrandSerializer(AbsoluteImageUrlMixin, serializers.ModelSerializer):
    image_url = serializers.SerializerMethodField()

    class Meta:
        model = PartnerBrand
        fields = ("id", "name", "kind", "image_url", "image_alt", "website_url")

    def get_image_url(self, obj):
        return self.absolute_image_url(obj.image)


class CustomerReviewSerializer(AbsoluteImageUrlMixin, serializers.ModelSerializer):
    image_url = serializers.SerializerMethodField()

    class Meta:
        model = CustomerReview
        fields = ("id", "customer_name", "service_name", "location", "quote", "rating", "image_url", "image_alt")

    def get_image_url(self, obj):
        return self.absolute_image_url(obj.image)


class SiteSerializer(AbsoluteImageUrlMixin, serializers.ModelSerializer):
    logo_url = serializers.SerializerMethodField()
    hero_image_url = serializers.SerializerMethodField()
    categories = CategorySerializer(many=True, read_only=True)
    sections = SiteSectionSerializer(many=True, read_only=True)
    partner_brands = PartnerBrandSerializer(many=True, read_only=True)
    customer_reviews = CustomerReviewSerializer(many=True, read_only=True)
    banners = serializers.SerializerMethodField()
    promo_banners = serializers.SerializerMethodField()

    class Meta:
        model = Site
        fields = (
            "id",
            "slug",
            "name",
            "tagline",
            "logo_url",
            "logo_alt",
            "primary_color",
            "accent_color",
            "hero_title",
            "hero_copy",
            "hero_image_url",
            "hero_image_alt",
            "banners",
            "promo_banners",
            "phone",
            "whatsapp_number",
            "email",
            "office_address",
            "map_embed_url",
            "categories",
            "sections",
            "partner_brands",
            "customer_reviews",
        )

    def get_logo_url(self, obj):
        return self.absolute_image_url(obj.logo)

    def get_hero_image_url(self, obj):
        return self.absolute_image_url(obj.hero_image)

    def get_banners(self, obj):
        banners = getattr(obj, "homepage_banners", None)
        if banners is None:
            banners = obj.banners.filter(is_active=True, show_on_homepage=True, category__isnull=True, placement=Banner.Placement.HERO).order_by("sort_order", "id")
        return BannerSerializer(banners, many=True, context=self.context).data

    def get_promo_banners(self, obj):
        banners = getattr(obj, "promotional_banners", None)
        if banners is None:
            banners = obj.banners.filter(is_active=True, show_on_homepage=True, placement=Banner.Placement.PROMO).order_by("sort_order", "id")
        return BannerSerializer(banners, many=True, context=self.context).data
