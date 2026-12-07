from django.contrib import admin
from django.utils.html import format_html

from .models import Category, PartnerBrand, ServiceCard, Site, SiteSection, Subcategory


class ImagePreviewAdminMixin:
    @admin.display(description="Current image")
    def image_preview(self, obj):
        image = next(
            (candidate for candidate in (
                getattr(obj, "image", None),
                getattr(obj, "logo", None),
                getattr(obj, "hero_image", None),
            ) if candidate),
            None,
        )
        if not image:
            return "No image uploaded"
        return format_html(
            '<img src="{}" alt="" style="max-height:72px;max-width:160px;object-fit:contain" />',
            image.url,
        )


class SiteSectionHelpMixin:
    def formfield_for_dbfield(self, db_field, request, **kwargs):
        if db_field.name == "section_key":
            kwargs["help_text"] = (
                "For GH Alexa homepage carousel slides, start the key with 'banner-' "
                "(for example, banner-appliance-care). The main Homepage image/title "
                "is the first slide; active banner sections follow it in sort order."
            )
        return super().formfield_for_dbfield(db_field, request, **kwargs)


class CategoryInline(admin.TabularInline):
    model = Category
    extra = 0
    show_change_link = True
    fields = ("name", "slug", "image", "icon_key", "sort_order", "is_active")
    prepopulated_fields = {"slug": ("name",)}


class SiteSectionInline(SiteSectionHelpMixin, admin.StackedInline):
    model = SiteSection
    extra = 0
    fields = ("section_key", "title", "body", "image", "image_alt", "sort_order", "is_active")
    prepopulated_fields = {"section_key": ("title",)}


class PartnerBrandInline(admin.TabularInline):
    model = PartnerBrand
    extra = 0
    fields = ("name", "kind", "image", "image_alt", "website_url", "sort_order", "is_active")


class SubcategoryInline(admin.TabularInline):
    model = Subcategory
    extra = 0
    show_change_link = True
    fields = ("name", "slug", "image", "sort_order", "is_active")
    prepopulated_fields = {"slug": ("name",)}


class ServiceCardInline(admin.TabularInline):
    model = ServiceCard
    extra = 0
    show_change_link = True
    fields = ("title", "slug", "image", "whatsapp_message", "sort_order", "is_active")
    prepopulated_fields = {"slug": ("title",)}


@admin.register(Site)
class SiteAdmin(ImagePreviewAdminMixin, admin.ModelAdmin):
    list_display = ("name", "slug", "is_published", "sort_order", "updated_at")
    list_filter = ("is_published",)
    search_fields = ("name", "slug", "tagline", "email", "phone")
    prepopulated_fields = {"slug": ("name",)}
    readonly_fields = ("image_preview", "created_at", "updated_at")
    inlines = (CategoryInline, SiteSectionInline, PartnerBrandInline)
    fieldsets = (
        ("Brand identity", {"fields": ("name", "slug", "tagline", "logo", "logo_alt", "image_preview")}),
        ("Colors", {"fields": ("primary_color", "accent_color")}),
        (
            "Homepage",
            {"fields": ("hero_title", "hero_copy", "hero_image", "hero_image_alt")},
        ),
        (
            "Contact and location",
            {"fields": ("phone", "whatsapp_number", "email", "office_address", "map_embed_url")},
        ),
        ("Publishing", {"fields": ("is_published", "sort_order", "created_at", "updated_at")}),
    )


@admin.register(Category)
class CategoryAdmin(ImagePreviewAdminMixin, admin.ModelAdmin):
    list_display = ("name", "site", "slug", "sort_order", "is_active")
    list_filter = ("site", "is_active")
    search_fields = ("name", "description", "site__name")
    prepopulated_fields = {"slug": ("name",)}
    readonly_fields = ("image_preview",)
    inlines = (SubcategoryInline,)
    fieldsets = (
        (None, {"fields": ("site", "name", "slug", "description", "icon_key")}),
        ("Image", {"fields": ("image", "image_alt", "image_preview")}),
        ("Display", {"fields": ("sort_order", "is_active")}),
    )


@admin.register(Subcategory)
class SubcategoryAdmin(ImagePreviewAdminMixin, admin.ModelAdmin):
    list_display = ("name", "category", "site_name", "slug", "sort_order", "is_active")
    list_filter = ("category__site", "is_active")
    search_fields = ("name", "description", "category__name")
    prepopulated_fields = {"slug": ("name",)}
    readonly_fields = ("image_preview",)
    inlines = (ServiceCardInline,)
    fieldsets = (
        (None, {"fields": ("category", "name", "slug", "description")}),
        ("Image", {"fields": ("image", "image_alt", "image_preview")}),
        ("Display", {"fields": ("sort_order", "is_active")}),
    )

    @admin.display(description="Website", ordering="category__site__name")
    def site_name(self, obj):
        return obj.category.site.name


@admin.register(ServiceCard)
class ServiceCardAdmin(ImagePreviewAdminMixin, admin.ModelAdmin):
    list_display = ("title", "subcategory", "site_name", "slug", "sort_order", "is_active")
    list_filter = ("subcategory__category__site", "is_active")
    search_fields = ("title", "description", "subcategory__name", "subcategory__category__name")
    prepopulated_fields = {"slug": ("title",)}
    readonly_fields = ("image_preview",)
    fieldsets = (
        (None, {"fields": ("subcategory", "title", "slug", "description", "whatsapp_message")}),
        ("Image", {"fields": ("image", "image_alt", "image_preview")}),
        ("Display", {"fields": ("sort_order", "is_active")}),
    )

    @admin.display(description="Website", ordering="subcategory__category__site__name")
    def site_name(self, obj):
        return obj.subcategory.category.site.name


@admin.register(SiteSection)
class SiteSectionAdmin(ImagePreviewAdminMixin, SiteSectionHelpMixin, admin.ModelAdmin):
    list_display = ("title", "site", "section_key", "sort_order", "is_active")
    list_filter = ("site", "is_active")
    search_fields = ("title", "section_key", "body", "site__name")
    prepopulated_fields = {"section_key": ("title",)}
    readonly_fields = ("image_preview",)


@admin.register(PartnerBrand)
class PartnerBrandAdmin(ImagePreviewAdminMixin, admin.ModelAdmin):
    list_display = ("name", "site", "kind", "sort_order", "is_active")
    list_filter = ("site", "kind", "is_active")
    search_fields = ("name", "site__name")
    readonly_fields = ("image_preview",)
