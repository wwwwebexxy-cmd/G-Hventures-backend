from pathlib import Path

from django.core.files import File
from django.core.management.base import BaseCommand

from content.models import Banner, Category, PartnerBrand, ServiceCard, Site, Subcategory


ASSET_DIR = Path(__file__).resolve().parents[2] / "seed_assets" / "alexa_groups"
BRAND_ASSET_DIR = Path(__file__).resolve().parents[2] / "seed_assets" / "alexa_brands"
REPAIR_BRANDS = ("Samsung", "LG", "Bosch", "Sony", "Toshiba", "Sharp")
DEFAULT_SERVICE_DETAILS = "Contact us on WhatsApp to confirm availability and service details."
PURIFIER_DETAILS = {
    "ro-service-and-repair": (
        "Inspection of leaks, low flow, taste and purifier performance.\n"
        "Filter and membrane condition check.\n"
        "Our team confirms parts and charges before repair."
    ),
    "ro-filter-replacement": (
        "Check the existing filter set and water quality.\n"
        "Replace the filters agreed in your service quotation.\n"
        "Test water flow and operation after the replacement."
    ),
    "water-purifier-installation": (
        "Check the proposed installation point and water connection.\n"
        "Mount and connect the purifier where compatible.\n"
        "Test for leaks and confirm normal water flow."
    ),
}
PURIFIER_DESCRIPTIONS = {
    "ro-service-and-repair": "Troubleshoot leaks, low flow and poor purifier performance.",
    "ro-filter-replacement": "Check and replace agreed RO filters, then test the water flow.",
    "water-purifier-installation": "Mount, connect and test your water purifier at home.",
}


def uses_shared_placeholder(image, category_slug):
    return not image or image.name == f"categories/{category_slug}.webp"


class Command(BaseCommand):
    help = "Add Alexa service-group images and starter repair brands without replacing dashboard uploads."

    def handle(self, *args, **options):
        site = Site.objects.filter(slug="alexa").first()
        if not site:
            self.stdout.write(self.style.WARNING("Alexa site is missing. Run seed_site_content first."))
            return

        groups_updated = 0
        services_updated = 0
        for category in Category.objects.filter(site=site):
            for group in Subcategory.objects.filter(category=category, parent__isnull=True):
                asset = ASSET_DIR / f"{group.slug}.webp"
                if not asset.is_file():
                    continue
                if uses_shared_placeholder(group.image, category.slug):
                    with asset.open("rb") as image_file:
                        group.image.save(f"alexa-{group.slug}.webp", File(image_file), save=True)
                    if not group.image_alt:
                        group.image_alt = group.name
                        group.save(update_fields=("image_alt",))
                    groups_updated += 1

                descendants = [group]
                for node in descendants:
                    descendants.extend(node.children.all())
                    if node.pk != group.pk and uses_shared_placeholder(node.image, category.slug):
                        node.image = group.image.name
                        if not node.image_alt:
                            node.image_alt = node.name
                            node.save(update_fields=("image", "image_alt"))
                        else:
                            node.save(update_fields=("image",))
                        groups_updated += 1

                    for service in node.services.all():
                        if uses_shared_placeholder(service.image, category.slug):
                            service.image = node.image.name or group.image.name
                            if not service.image_alt:
                                service.image_alt = service.title
                                service.save(update_fields=("image", "image_alt"))
                            else:
                                service.save(update_fields=("image",))
                            services_updated += 1

        purifier = Subcategory.objects.filter(category__site=site, category__slug="appliance-care", slug="water-purifier").first()
        if purifier:
            plan, _ = ServiceCard.objects.get_or_create(
                subcategory=purifier,
                slug="water-purifier-annual-maintenance-plan",
                defaults={
                    "title": "Water purifier annual maintenance plan",
                    "description": "Ask about planned RO maintenance and filter checks for your home.",
                    "detail_points": (
                        "Scheduled purifier performance and water-quality checks.\n"
                        "Filter, membrane and tank condition reviewed during visits.\n"
                        "Visit frequency, parts coverage and charges confirmed before booking."
                    ),
                    "whatsapp_message": "Hello, I would like to enquire about the water purifier annual maintenance plan.",
                    "sort_order": 3,
                },
            )
            if not plan.image:
                plan.image = purifier.image.name
                plan.image_alt = plan.title
                plan.save(update_fields=("image", "image_alt"))
            for service in purifier.services.filter(slug__in=PURIFIER_DETAILS):
                update_fields = []
                if not service.detail_points.strip() or service.detail_points.strip() == DEFAULT_SERVICE_DETAILS:
                    service.detail_points = PURIFIER_DETAILS[service.slug]
                    update_fields.append("detail_points")
                if service.description.strip() == "Contact us on WhatsApp to confirm availability and details.":
                    service.description = PURIFIER_DESCRIPTIONS[service.slug]
                    update_fields.append("description")
                if update_fields:
                    service.save(update_fields=update_fields)

        handyman = Category.objects.filter(site=site, slug="handyman").first()
        if handyman and not handyman.banners.filter(placement=Banner.Placement.CATEGORY).exists():
            banner = Banner.objects.create(
                site=site,
                category=handyman,
                title="Handyman help for the work around your home",
                body="Explore electrical, plumbing, carpentry, painting and general home repairs.",
                image_alt="Handyman service at home",
                placement=Banner.Placement.CATEGORY,
                show_on_homepage=True,
                sort_order=0,
            )
            if handyman.image:
                banner.image = handyman.image.name
                banner.save(update_fields=("image",))

        brands_created = 0
        brand_images_updated = 0
        for order, name in enumerate(REPAIR_BRANDS):
            brand, created = PartnerBrand.objects.get_or_create(
                site=site,
                kind=PartnerBrand.Kind.REPAIR,
                name=name,
                defaults={"sort_order": order},
            )
            brands_created += created
            asset = BRAND_ASSET_DIR / f"{name.lower()}.webp"
            if asset.is_file() and not brand.image:
                with asset.open("rb") as image_file:
                    brand.image.save(f"alexa-{name.lower()}.webp", File(image_file), save=True)
                brand.image_alt = f"{name} logo"
                brand.save(update_fields=("image_alt",))
                brand_images_updated += 1

        self.stdout.write(self.style.SUCCESS(
            f"Alexa visuals ready: {groups_updated} groups, {services_updated} services, "
            f"{brands_created} repair brands added, {brand_images_updated} brand images."
        ))
