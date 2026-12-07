from django.core.management.base import BaseCommand
from django.utils.text import slugify

from content.models import Category, ServiceCard, Site, SiteSection, Subcategory


CONTACT = {
    "phone": "+91 9180288250",
    "whatsapp_number": "+91 8111237398",
    "email": "ghventure.office@gmail.com",
    "office_address": (
        "Akshaya Colony, Shirur Park Road, near IBMR College, "
        "Hubballi, Karnataka – 580021, India."
    ),
}

SITES = {
    "gh-ventures": {
        "name": "G&H VENTURES",
        "tagline": "Convenient services, all under one roof",
        "primary_color": "#183E73",
        "accent_color": "#C92635",
        "hero_title": "Everyday services, brought together.",
        "hero_copy": "Explore trusted home and digital services from G&H VENTURES.",
        "sort_order": 0,
    },
    "alexa": {
        "name": "GH Alexa Home Appliances",
        "tagline": "Book online doorstep services",
        "primary_color": "#0C3C75",
        "accent_color": "#D52B35",
        "hero_title": "Home care, made easier.",
        "hero_copy": "Browse appliance, beauty, home care and handyman services near you.",
        "sort_order": 1,
    },
    "bharat": {
        "name": "GH Bharat Digital Point",
        "tagline": "Your smart digital services",
        "primary_color": "#0C3C75",
        "accent_color": "#EF741E",
        "hero_title": "Digital services, made accessible.",
        "hero_copy": "Get convenient assistance with everyday digital service needs.",
        "sort_order": 2,
    },
}

SECTIONS = {
    "gh-ventures": [
        (
            "about",
            "About G&H VENTURES",
            "G&H VENTURES is a multi-service business venture committed to providing convenient, reliable and affordable solutions under one roof. Through our brands GH FixKart and GH Bharat Digital Point, we bring together home appliance repair, handyman services, beauty care, annual maintenance contracts and digital services. Our objective is to simplify everyday customer needs by making essential services easier to access.",
        ),
        (
            "vision",
            "Our Vision",
            "To become a trusted and preferred multi-service brand in India by making essential home and digital services easily accessible to every customer.",
        ),
        (
            "mission",
            "Our Mission",
            "Deliver reliable and affordable services.\nProvide convenient online booking.\nConnect customers with skilled professionals.\nMaintain transparency and service quality.\nBuild long-term customer relationships.",
        ),
        ("privacy-policy", "Privacy Policy", "Customer data protection."),
        ("terms-conditions", "Terms & Conditions", "Service rules."),
        (
            "cancellation-refund",
            "Cancellation & Refund",
            "Cancellation and refund rules.",
        ),
        (
            "warranty-policy",
            "Warranty Policy",
            "Applicable service warranty.",
        ),
    ],
    "alexa": [
        (
            "about",
            "About GH Alexa",
            "Home appliance repair, home care and handyman services for Hubballi–Dharwad. Contact us on WhatsApp to ask about availability and service details.",
        ),
        (
            "franchise",
            "Become a Franchise Partner",
            "Interested in joining our service network? Contact our team on WhatsApp to discuss franchise opportunities.",
        ),
    ],
    "bharat": [
        (
            "about",
            "About GH Bharat Digital Point",
            "A convenient local point for everyday digital service assistance in Hubballi–Dharwad. Contact us to confirm the service and documents required for your request.",
        ),
        (
            "franchise",
            "Become a Franchise Partner",
            "Interested in becoming a partner? Contact our team on WhatsApp to discuss the next steps.",
        ),
    ],
}

CATALOG = {
    "alexa": [
        (
            "Appliance Care",
            "appliance",
            [
                ("Air Conditioner", ["AC service and repair", "AC installation", "AC gas refill", "AC maintenance"]),
                ("Refrigerator", ["Refrigerator repair", "Refrigerator maintenance", "Fridge cooling enquiry"]),
                ("Washing Machine", ["Washing machine repair", "Washing machine installation", "Washer maintenance"]),
                ("Television", ["LED TV repair", "TV installation", "Wall mount installation"]),
                ("Water Purifier", ["RO service and repair", "RO filter replacement", "Water purifier installation"]),
                ("Microwave", ["Microwave oven repair", "Microwave maintenance"]),
                ("Kitchen Chimney", ["Chimney repair and service", "Kitchen chimney cleaning"]),
                ("Geyser", ["Geyser repair and service", "Geyser installation"]),
                ("Air Purifier", ["Air purifier service", "Air purifier filter replacement"]),
                ("Vacuum Cleaner", ["Vacuum cleaner repair", "Vacuum cleaner service"]),
                ("Annual Maintenance", ["Appliance maintenance enquiry", "Annual maintenance plan enquiry"]),
            ],
        ),
        (
            "Beauty Care",
            "beauty",
            [
                ("Salon at Home", ["At-home beauty service enquiry", "Hair care service enquiry"]),
                ("Bridal and Makeup", ["Makeup service enquiry", "Bridal service enquiry"]),
                ("Facial and Skin Care", ["Facial service enquiry", "Skin care service enquiry"]),
                ("Manicure and Pedicure", ["Manicure service enquiry", "Pedicure service enquiry"]),
            ],
        ),
        (
            "Home Care",
            "home",
            [
                ("Home Cleaning", ["Home cleaning enquiry", "Deep cleaning enquiry"]),
                ("Pest Control", ["Pest control service enquiry"]),
                ("Sofa and Carpet Care", ["Sofa cleaning enquiry", "Carpet cleaning enquiry"]),
                ("Kitchen and Bathroom", ["Kitchen cleaning enquiry", "Bathroom cleaning enquiry"]),
            ],
        ),
        (
            "Handyman",
            "handyman",
            [
                ("Electrical", ["Electrician service enquiry"]),
                ("Plumbing", ["Plumber service enquiry"]),
                ("Carpentry", ["Carpenter service enquiry"]),
                ("Painting", ["Home painting enquiry"]),
                ("General Home Repairs", ["Minor home repair enquiry", "Installation assistance enquiry"]),
            ],
        ),
    ],
    "bharat": [
        (
            "Digital Services",
            "digital",
            [
                ("GST Suvidha", ["GST registration assistance", "GST return filing assistance"]),
                ("Ayushman Bharat", ["Ayushman Bharat service enquiry"]),
                ("Government Forms", ["Online form filling assistance"]),
                ("Utility Services", ["Bill payment and recharge enquiry"]),
            ],
        ),
        (
            "Digital Point",
            "point",
            [
                ("Digital Kendra", ["Digital Kendra service enquiry"]),
                ("Digital Store", ["Digital Store product enquiry"]),
                ("Jan Aushadhi Information", ["Jan Aushadhi service enquiry"]),
            ],
        ),
    ],
}


class Command(BaseCommand):
    help = "Create editable starter content for the G&H Ventures, Alexa, and Bharat sites."

    def handle(self, *args, **options):
        sites = {}
        for slug, defaults in SITES.items():
            site, created = Site.objects.get_or_create(
                slug=slug,
                defaults={**defaults, **CONTACT},
            )
            sites[slug] = site
            self.stdout.write(f"{'Created' if created else 'Found'} site: {site.name}")

        for slug, sections in SECTIONS.items():
            for key, title, body in sections:
                SiteSection.objects.get_or_create(
                    site=sites[slug],
                    section_key=key,
                    defaults={"title": title, "body": body},
                )

        for site_slug, categories in CATALOG.items():
            site = sites[site_slug]
            for category_order, (category_name, icon_key, subcategory_data) in enumerate(categories):
                category, _ = Category.objects.get_or_create(
                    site=site,
                    slug=slugify(category_name),
                    defaults={"name": category_name, "icon_key": icon_key, "sort_order": category_order},
                )
                for subcategory_order, (subcategory_name, service_titles) in enumerate(subcategory_data):
                    subcategory, _ = Subcategory.objects.get_or_create(
                        category=category,
                        slug=slugify(subcategory_name),
                        defaults={"name": subcategory_name, "sort_order": subcategory_order},
                    )
                    for service_order, title in enumerate(service_titles):
                        ServiceCard.objects.get_or_create(
                            subcategory=subcategory,
                            slug=slugify(title),
                            defaults={
                                "title": title,
                                "description": "Contact us on WhatsApp to confirm availability and details.",
                                "whatsapp_message": f"Hello, I would like to enquire about {title}.",
                                "sort_order": service_order,
                            },
                        )

        self.stdout.write(self.style.SUCCESS("Starter content is ready. Existing admin edits were preserved."))
