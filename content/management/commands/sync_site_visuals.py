from pathlib import Path

from django.core.files import File
from django.core.management.base import BaseCommand

from content.models import Banner, Category, ServiceCard, Site, SiteSection, Subcategory


ASSETS = Path(__file__).resolve().parents[2] / "seed_assets" / "site_visuals"
CATEGORY_ASSETS = {
    "alexa": {
        "appliance-care": "appliance-care",
        "beauty-care": "beauty-care",
        "home-care": "home-care",
        "handyman": "handyman",
    },
    "bharat": {
        "digital-services": "digital-services",
        "digital-point": "digital-point",
        "business-tax-services": "business-tax",
        "loan-services": "loans",
        "recharge-bill-payments": "recharge",
        "travel-services": "travel",
        "banking-services": "banking",
        "education-services": "education",
    },
}
BEAUTY_SECTIONS = (
    ("premium-beauty-makeup", "Makeup products", "premium-makeup", "Makeup palettes, brushes and lipstick"),
    ("premium-beauty-skin", "Skin care products", "premium-skin-care", "Skin care serums and cream jars"),
    ("premium-beauty-hair", "Hair care products", "premium-hair-care", "Hair care bottles, brushes and styling tools"),
)


def add_image_if_missing(instance, field, filename, alt_field=None, alt=""):
    if getattr(instance, field):
        return False
    path = ASSETS / filename
    with path.open("rb") as source:
        getattr(instance, field).save(filename, File(source), save=False)
    fields = [field]
    if alt_field and not getattr(instance, alt_field):
        setattr(instance, alt_field, alt)
        fields.append(alt_field)
    instance.save(update_fields=fields)
    return True


class Command(BaseCommand):
    help = "Populate missing website visuals and editable Alexa beauty product sections."

    def handle(self, *args, **options):
        updated = 0
        for site in Site.objects.filter(slug__in=("alexa", "bharat", "gh-ventures")):
            updated += add_image_if_missing(site, "logo", f"{site.slug}.png", "logo_alt", site.name)
            hero = {"alexa": "appliance-care.webp", "bharat": "digital-services.webp"}.get(site.slug)
            if hero:
                updated += add_image_if_missing(site, "hero_image", hero, "hero_image_alt", f"{site.name} services")

            for category in Category.objects.filter(site=site):
                asset = CATEGORY_ASSETS.get(site.slug, {}).get(category.slug)
                if asset:
                    updated += add_image_if_missing(category, "image", f"{asset}.webp", "image_alt", category.name)
                if not category.image:
                    continue
                for banner in Banner.objects.filter(category=category):
                    if not banner.image:
                        banner.image = category.image.name
                        banner.image_alt = banner.image_alt or category.image_alt
                        banner.save(update_fields=("image", "image_alt"))
                        updated += 1
                # Existing Alexa service-specific images take priority. For other
                # missing images use the category visual as a contextual fallback.
                for group in Subcategory.objects.filter(category=category):
                    if not group.image:
                        group.image = category.image.name
                        group.image_alt = group.image_alt or category.image_alt
                        group.save(update_fields=("image", "image_alt"))
                        updated += 1
                    for service in ServiceCard.objects.filter(subcategory=group):
                        if not service.image:
                            service.image = group.image.name
                            service.image_alt = service.image_alt or group.image_alt or group.name
                            service.save(update_fields=("image", "image_alt"))
                            updated += 1

            if site.slug == "alexa":
                for index, (key, title, asset, alt) in enumerate(BEAUTY_SECTIONS):
                    section, _ = SiteSection.objects.get_or_create(
                        site=site,
                        section_key=key,
                        defaults={
                            "title": title,
                            "body": "Ask our team about available product options when you enquire.",
                            "sort_order": 100 + index,
                        },
                    )
                    updated += add_image_if_missing(section, "image", f"{asset}.webp", "image_alt", alt)

        self.stdout.write(self.style.SUCCESS(f"Updated {updated} missing image fields."))
