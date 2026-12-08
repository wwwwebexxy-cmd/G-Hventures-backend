from django.core.management.base import BaseCommand
from django.db.models import Q
from django.utils.text import slugify

from content.models import Banner, Category, ServiceCard, Site, SiteSection, Subcategory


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
                ("Refrigerator", []),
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
                    ("Digital Center", ["Digital Center service enquiry"]),
                ("Digital Kendra", ["Digital Kendra service enquiry"]),
                ("Digital Store", ["Digital Store product enquiry"]),
                    ("Ayurvedic Center", ["Ayurvedic Center service enquiry"]),
                    ("Jan Aushadhi Kendra", ["Jan Aushadhi service enquiry"]),
            ],
        ),
        (
            "Business & Tax Services",
            "business",
            [
                (
                    "GST Services",
                    [
                        "GST Registration and Certificate", "GSTR 10", "GST Reconciliation",
                        "GST Return Filing", "GST Return Filing (Regular)", "GST Audit", "GSTR 8",
                        "GST Surrender", "GSTR 7", "IEC Amendment", "E-way Bill",
                        "GST Annual Return (GSTR 9 / 9A)", "GST Cash Refund",
                    ],
                ),
                (
                    "Company Registration",
                    [
                        "Sole Proprietorship", "Partnership Deed", "Limited Liability Partnership (LLP)",
                        "Public Limited Company", "Section 8 Company", "Partnership Registration",
                        "One Person Company", "Private Limited Company", "Nidhi Company", "PAN and TAN",
                    ],
                ),
                (
                    "CA Services",
                    [
                        "Accounting", "Advance Tax", "CA Certification", "DIN", "RERA Registration",
                        "ROC E-Filing", "FSSAI Registration", "GEM Registration", "IEC Registration",
                        "Income Tax Audit", "Income Tax Return", "TDS Services", "Trademark Registration",
                        "Balance Sheet", "Profit and Loss Account",
                    ],
                ),
                (
                    "Registration Services",
                    [
                        "Digital Signature", "MSME Registration", "Trade License", "Professional Tax",
                        "LUT Filing", "Trust Audit",
                    ],
                ),
                (
                    "Online Seller Onboarding",
                    ["Amazon Seller Onboarding Assistance", "ONDC Seller Onboarding Assistance"],
                ),
            ],
        ),
        (
            "Loan Services",
            "loans",
            [("Loan Assistance", ["Mudra Loan", "Personal Loan", "Business Loan", "Home Loan", "Loan Against Property"])],
        ),
        (
            "Recharge & Bill Payments",
            "recharge",
            [
                (
                    "Recharge and Utility Payments",
                    [
                        "Prepaid Mobile Recharge", "Postpaid Mobile Bill Payment", "DTH Recharge",
                        "Data Card Recharge", "Gas Pipeline Bill Payment", "Electricity Bill Payment",
                        "Insurance Premium Payment",
                    ],
                )
            ],
        ),
        (
            "Travel Services",
            "travel",
            [
                (
                    "Travel Booking",
                    [
                        "Flight Ticket Booking", "Hotel Booking", "Holiday Package Booking",
                        "Travel Insurance", "Train Ticket Booking", "Passport Sewa Assistance",
                    ],
                )
            ],
        ),
        (
            "Banking Services",
            "banking",
            [
                (
                    "Banking and Identity",
                    ["Domestic Money Transfer", "Aadhaar Enabled Payment System (AePS)", "PAN Card Services"],
                )
            ],
        ),
        (
            "Education Services",
            "education",
            [
                (
                    "Learning Support",
                    ["Online Study Module for All Classes", "Handwriting Improvement Program"],
                )
            ],
        ),
    ],
}

CATEGORY_IMAGES = {
    "alexa": {
        "appliance-care": ("appliance-care.webp", "GH Alexa technician servicing a home air conditioner"),
        "beauty-care": ("beauty-care.webp", "GH Alexa beauty professional providing a facial at home"),
        "home-care": ("home-care.webp", "GH Alexa home-care professional cleaning a sofa"),
        "handyman": ("handyman.webp", "GH Alexa electrician completing a home repair"),
    },
    "bharat": {
        "digital-services": ("digital-services.webp", "Local digital-services professional helping a customer online"),
        "digital-point": ("digital-point.webp", "Welcoming neighborhood digital-service counter"),
        "business-tax-services": ("business-tax.webp", "Local business owner speaking with a services advisor"),
        "loan-services": ("loans.webp", "Customer reviewing a business plan with a financial advisor"),
        "recharge-bill-payments": ("recharge.webp", "Customer receiving help with a mobile payment"),
        "travel-services": ("travel.webp", "Couple planning a trip with a local travel advisor"),
        "banking-services": ("banking.webp", "Customer using a neighborhood banking service"),
        "education-services": ("education.webp", "Tutor helping a student study at home"),
    },
}

HOMEPAGE_BANNERS = [
    {
        "title": "Appliance care, right at home.",
        "body": "Explore trusted appliance repair, installation and maintenance services.",
        "category_slug": "appliance-care",
        "sort_order": 0,
        "button_label": "Explore appliance care",
        "button_url": "/alexa/appliance-care",
    },
    {
        "title": "Beauty services on your schedule.",
        "body": "Find at-home beauty and personal care services for your needs.",
        "category_slug": "beauty-care",
        "sort_order": 1,
        "button_label": "Explore beauty care",
        "button_url": "/alexa/beauty-care",
    },
    {
        "title": "A little help around the home.",
        "body": "Connect with local home care and handyman services in Hubballi–Dharwad.",
        "category_slug": "home-care",
        "sort_order": 2,
        "button_label": "Explore home care",
        "button_url": "/alexa/home-care",
    },
]

FEATURED_SERVICES = {
    "AC service and repair",
    "At-home beauty service enquiry",
    "Home cleaning enquiry",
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
                category_slug = slugify(category_name)
                image_data = CATEGORY_IMAGES.get(site_slug, {}).get(category_slug)
                category_defaults = {"name": category_name, "icon_key": icon_key, "sort_order": category_order}
                if image_data:
                    category_defaults.update({
                        "image": f"categories/{image_data[0]}",
                        "image_alt": image_data[1],
                    })
                category, _ = Category.objects.get_or_create(
                    site=site,
                    slug=category_slug,
                    defaults=category_defaults,
                )
                if image_data:
                    changed_fields = []
                    if not category.image:
                        category.image = f"categories/{image_data[0]}"
                        changed_fields.append("image")
                    if not category.image_alt:
                        category.image_alt = image_data[1]
                        changed_fields.append("image_alt")
                    if changed_fields:
                        category.save(update_fields=changed_fields)
                for subcategory_order, (subcategory_name, service_titles) in enumerate(subcategory_data):
                    legacy_jan_aushadhi = None
                    if site_slug == "bharat" and subcategory_name == "Jan Aushadhi Kendra":
                        legacy_jan_aushadhi = Subcategory.objects.filter(
                            category=category,
                            slug="jan-aushadhi-information",
                        ).first()

                    if legacy_jan_aushadhi:
                        subcategory = legacy_jan_aushadhi
                        if legacy_jan_aushadhi.name == "Jan Aushadhi Information":
                            legacy_jan_aushadhi.name = subcategory_name
                            legacy_jan_aushadhi.save(update_fields=("name",))
                            duplicate, _ = Subcategory.objects.get_or_create(
                                category=category,
                                slug=slugify(subcategory_name),
                                defaults={"name": subcategory_name, "sort_order": subcategory_order},
                            )
                            if duplicate.pk != legacy_jan_aushadhi.pk and duplicate.is_active:
                                duplicate.is_active = False
                                duplicate.save(update_fields=("is_active",))
                    else:
                        subcategory, _ = Subcategory.objects.get_or_create(
                            category=category,
                            slug=slugify(subcategory_name),
                            defaults={"name": subcategory_name, "sort_order": subcategory_order},
                        )
                    for service_order, title in enumerate(service_titles):
                        seller_service = title.startswith(("Amazon Seller", "ONDC Seller"))
                        details = (
                            "Seller eligibility and platform policies apply.\n"
                            "Our team can guide onboarding and catalog listing; approval and fees are set by the platform."
                            if seller_service
                            else (
                                "Required documents and eligibility depend on the selected service.\n"
                                "Confirm applicable charges and processing details with our team before proceeding."
                                if site_slug == "bharat"
                                else "Contact us on WhatsApp to confirm availability and service details."
                            )
                        )
                        ServiceCard.objects.get_or_create(
                            subcategory=subcategory,
                            slug=slugify(title),
                            defaults={
                                "title": title,
                                "description": (
                                    "Get assistance with seller account setup and product catalog listing."
                                    if seller_service
                                    else "Contact us on WhatsApp to confirm availability, documents and details."
                                ),
                                "detail_points": details,
                                "whatsapp_message": f"Hello, I would like to enquire about {title}.",
                                "sort_order": service_order,
                                "is_featured": title in FEATURED_SERVICES,
                            },
                        )

        appliance = Category.objects.filter(site=sites["alexa"], slug="appliance-care").first()
        if appliance:
            refrigerator, _ = Subcategory.objects.get_or_create(
                category=appliance,
                slug="refrigerator",
                defaults={"name": "Refrigerator", "sort_order": 1},
            )
            refrigeration, _ = Subcategory.objects.get_or_create(
                category=appliance,
                parent=refrigerator,
                slug="refrigeration",
                defaults={"name": "Refrigeration", "sort_order": 0},
            )
            installation, _ = Subcategory.objects.get_or_create(
                category=appliance,
                parent=refrigerator,
                slug="installation",
                defaults={"name": "Installation", "sort_order": 1},
            )
            ServiceCard.objects.filter(
                subcategory=refrigerator,
                slug__in=("refrigerator-repair", "refrigerator-maintenance", "fridge-cooling-enquiry"),
            ).update(subcategory=refrigeration)
            ServiceCard.objects.get_or_create(
                subcategory=installation,
                slug="refrigerator-installation",
                defaults={
                    "title": "Refrigerator installation",
                    "description": "Contact us on WhatsApp to confirm availability and details.",
                    "whatsapp_message": "Hello, I would like to enquire about refrigerator installation.",
                    "sort_order": 0,
                },
            )

        alexa_site = sites["alexa"]
        for banner_data in HOMEPAGE_BANNERS:
            category = Category.objects.filter(
                site=alexa_site,
                slug=banner_data["category_slug"],
            ).first()
            if not category:
                continue
            title = banner_data["title"]
            defaults = {key: value for key, value in banner_data.items() if key != "category_slug"}
            Banner.objects.get_or_create(
                site=alexa_site,
                title=title,
                defaults={
                    **defaults,
                    "category": category,
                    "show_on_homepage": True,
                },
            )

        brand_categories = Category.objects.filter(site__slug__in=CATEGORY_IMAGES.keys()).exclude(image="")
        for category in brand_categories:
            for subcategory in Subcategory.objects.filter(category=category).filter(
                Q(image__isnull=True) | Q(image="")
            ):
                subcategory.image = category.image.name
                subcategory.image_alt = subcategory.image_alt or f"{subcategory.name} service group"
                subcategory.save(update_fields=("image", "image_alt"))

            for service in ServiceCard.objects.filter(subcategory__category=category).filter(
                Q(image__isnull=True) | Q(image="")
            ):
                service.image = category.image.name
                service.image_alt = service.image_alt or f"{service.title} service"
                service.save(update_fields=("image", "image_alt"))

        for banner in Banner.objects.filter(site__slug__in=CATEGORY_IMAGES.keys()).filter(
            Q(image__isnull=True) | Q(image="")
        ):
            banner_category = banner.category or brand_categories.filter(site=banner.site).first()
            if banner_category and banner_category.image:
                banner.image = banner_category.image.name
                banner.image_alt = banner.image_alt or banner.title
                banner.save(update_fields=("image", "image_alt"))

        self.stdout.write(self.style.SUCCESS("Starter content is ready. Existing admin edits were preserved."))
