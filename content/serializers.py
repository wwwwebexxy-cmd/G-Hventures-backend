from rest_framework import serializers

from .models import Category, PartnerBrand, ServiceCard, Site, SiteSection, Subcategory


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
        fields = ("id", "title", "slug", "description", "image_url", "image_alt", "whatsapp_message")

    def get_image_url(self, obj):
        return self.absolute_image_url(obj.image)


class SubcategorySerializer(AbsoluteImageUrlMixin, serializers.ModelSerializer):
    image_url = serializers.SerializerMethodField()
    services = ServiceCardSerializer(many=True, read_only=True)

    class Meta:
        model = Subcategory
        fields = ("id", "name", "slug", "description", "image_url", "image_alt", "services")

    def get_image_url(self, obj):
        return self.absolute_image_url(obj.image)


class CategorySerializer(AbsoluteImageUrlMixin, serializers.ModelSerializer):
    image_url = serializers.SerializerMethodField()
    subcategories = SubcategorySerializer(many=True, read_only=True)

    class Meta:
        model = Category
        fields = (
            "id",
            "name",
            "slug",
            "description",
            "image_url",
            "image_alt",
            "icon_key",
            "subcategories",
        )

    def get_image_url(self, obj):
        return self.absolute_image_url(obj.image)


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


class SiteSerializer(AbsoluteImageUrlMixin, serializers.ModelSerializer):
    logo_url = serializers.SerializerMethodField()
    hero_image_url = serializers.SerializerMethodField()
    categories = CategorySerializer(many=True, read_only=True)
    sections = SiteSectionSerializer(many=True, read_only=True)
    partner_brands = PartnerBrandSerializer(many=True, read_only=True)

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
            "phone",
            "whatsapp_number",
            "email",
            "office_address",
            "map_embed_url",
            "categories",
            "sections",
            "partner_brands",
        )

    def get_logo_url(self, obj):
        return self.absolute_image_url(obj.logo)

    def get_hero_image_url(self, obj):
        return self.absolute_image_url(obj.hero_image)
