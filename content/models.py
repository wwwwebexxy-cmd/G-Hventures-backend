from django.core.validators import MaxValueValidator, MinValueValidator, RegexValidator
from django.db import models
from django.utils.text import slugify

from .validators import validate_uploaded_image


color_validator = RegexValidator(
    regex=r"^#[0-9A-Fa-f]{6}$",
    message="Use a six-character hexadecimal color such as #123456.",
)


class Site(models.Model):
    slug = models.SlugField(max_length=40, unique=True)
    name = models.CharField(max_length=120)
    tagline = models.CharField(max_length=180, blank=True)
    logo = models.ImageField(
        upload_to="sites/logos/",
        blank=True,
        null=True,
        validators=[validate_uploaded_image],
    )
    logo_alt = models.CharField(max_length=180, blank=True)
    primary_color = models.CharField(max_length=7, default="#153F72", validators=[color_validator])
    accent_color = models.CharField(max_length=7, default="#D52D35", validators=[color_validator])
    hero_title = models.CharField(max_length=180, blank=True)
    hero_copy = models.TextField(blank=True)
    hero_image = models.ImageField(
        upload_to="sites/hero/",
        blank=True,
        null=True,
        validators=[validate_uploaded_image],
    )
    hero_image_alt = models.CharField(max_length=180, blank=True)
    phone = models.CharField(max_length=24, blank=True)
    whatsapp_number = models.CharField(max_length=24, blank=True)
    email = models.EmailField(blank=True)
    office_address = models.TextField(blank=True)
    map_embed_url = models.URLField(blank=True)
    is_published = models.BooleanField(default=True)
    sort_order = models.PositiveSmallIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ("sort_order", "name")
        verbose_name = "website"
        verbose_name_plural = "websites"

    def __str__(self):
        return self.name


class SiteSection(models.Model):
    site = models.ForeignKey(Site, related_name="sections", on_delete=models.CASCADE)
    section_key = models.SlugField(max_length=50)
    title = models.CharField(max_length=180)
    body = models.TextField(blank=True)
    image = models.ImageField(
        upload_to="sections/",
        blank=True,
        null=True,
        validators=[validate_uploaded_image],
    )
    image_alt = models.CharField(max_length=180, blank=True)
    sort_order = models.PositiveSmallIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ("sort_order", "title")
        constraints = [
            models.UniqueConstraint(fields=("site", "section_key"), name="unique_site_section_key")
        ]

    def __str__(self):
        return f"{self.site.name}: {self.title}"


class Category(models.Model):
    site = models.ForeignKey(Site, related_name="categories", on_delete=models.CASCADE)
    name = models.CharField(max_length=100)
    slug = models.SlugField(max_length=120)
    description = models.TextField(blank=True)
    hero_title = models.CharField(max_length=180, blank=True)
    hero_copy = models.TextField(blank=True)
    image = models.ImageField(
        upload_to="categories/",
        blank=True,
        null=True,
        validators=[validate_uploaded_image],
    )
    image_alt = models.CharField(max_length=180, blank=True)
    icon_key = models.CharField(max_length=32, blank=True)
    sort_order = models.PositiveSmallIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ("sort_order", "name")
        constraints = [
            models.UniqueConstraint(fields=("site", "slug"), name="unique_site_category_slug")
        ]
        verbose_name_plural = "categories"

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.site.name}: {self.name}"


class Banner(models.Model):
    class Placement(models.TextChoices):
        HERO = "hero", "Homepage hero"
        PROMO = "promo", "Homepage promotion"
        CATEGORY = "category", "Category feature banner"

    site = models.ForeignKey(Site, related_name="banners", on_delete=models.CASCADE)
    category = models.ForeignKey(
        Category,
        related_name="banners",
        on_delete=models.CASCADE,
        blank=True,
        null=True,
    )
    title = models.CharField(max_length=180)
    body = models.TextField(blank=True)
    image = models.ImageField(
        upload_to="banners/",
        blank=True,
        null=True,
        validators=[validate_uploaded_image],
    )
    image_alt = models.CharField(max_length=180, blank=True)
    button_label = models.CharField(max_length=80, blank=True)
    button_url = models.CharField(max_length=240, blank=True)
    placement = models.CharField(max_length=12, choices=Placement.choices, default=Placement.HERO)
    show_on_homepage = models.BooleanField(default=False)
    sort_order = models.PositiveSmallIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ("sort_order", "id")

    def clean(self):
        super().clean()
        if self.category_id and self.site_id and self.category.site_id != self.site_id:
            from django.core.exceptions import ValidationError

            raise ValidationError({"category": "Choose a category from the selected website."})

    def save(self, *args, **kwargs):
        if self.category_id:
            self.site_id = self.category.site_id
        super().save(*args, **kwargs)

    def __str__(self):
        target = self.category.name if self.category_id else "Homepage"
        return f"{self.site.name}: {target} — {self.title}"


class Subcategory(models.Model):
    category = models.ForeignKey(Category, related_name="subcategories", on_delete=models.CASCADE)
    parent = models.ForeignKey(
        "self",
        related_name="children",
        on_delete=models.CASCADE,
        blank=True,
        null=True,
    )
    name = models.CharField(max_length=110)
    slug = models.SlugField(max_length=130)
    description = models.TextField(blank=True)
    image = models.ImageField(
        upload_to="subcategories/",
        blank=True,
        null=True,
        validators=[validate_uploaded_image],
    )
    image_alt = models.CharField(max_length=180, blank=True)
    sort_order = models.PositiveSmallIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ("sort_order", "name")
        constraints = [
            models.UniqueConstraint(
                fields=("category", "slug"), name="unique_category_subcategory_slug"
            )
        ]
        verbose_name = "subcategory"
        verbose_name_plural = "subcategories"

    def clean(self):
        super().clean()
        if self.parent_id and self.category_id and self.parent.category_id != self.category_id:
            from django.core.exceptions import ValidationError

            raise ValidationError({"parent": "Nested service groups must stay in the same category."})

        ancestor = self.parent
        visited = set()
        while ancestor is not None:
            if ancestor.pk and ancestor.pk in visited:
                break
            if self.pk and ancestor.pk == self.pk:
                from django.core.exceptions import ValidationError

                raise ValidationError({"parent": "A service group cannot be its own ancestor."})
            if ancestor.pk:
                visited.add(ancestor.pk)
            ancestor = ancestor.parent

    def save(self, *args, **kwargs):
        if self.parent_id:
            self.category_id = self.parent.category_id
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.parent.name if self.parent_id else self.category.name}: {self.name}"


class ServiceCard(models.Model):
    subcategory = models.ForeignKey(Subcategory, related_name="services", on_delete=models.CASCADE)
    title = models.CharField(max_length=140)
    slug = models.SlugField(max_length=160)
    description = models.TextField(blank=True)
    detail_points = models.TextField(
        blank=True,
        help_text="Enter one customer-facing detail per line.",
    )
    price = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    image = models.ImageField(
        upload_to="services/",
        blank=True,
        null=True,
        validators=[validate_uploaded_image],
    )
    image_alt = models.CharField(max_length=180, blank=True)
    whatsapp_message = models.CharField(max_length=240, blank=True)
    is_featured = models.BooleanField(default=False)
    sort_order = models.PositiveSmallIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ("sort_order", "title")
        constraints = [
            models.UniqueConstraint(
                fields=("subcategory", "slug"), name="unique_subcategory_service_slug"
            )
        ]

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.subcategory.name}: {self.title}"


class PartnerBrand(models.Model):
    class Kind(models.TextChoices):
        REPAIR = "repair", "Brand we repair"
        SERVICE = "service", "Service partner"
        OTHER = "other", "Other brand"

    site = models.ForeignKey(Site, related_name="partner_brands", on_delete=models.CASCADE)
    name = models.CharField(max_length=100)
    kind = models.CharField(max_length=12, choices=Kind.choices, default=Kind.REPAIR)
    image = models.ImageField(
        upload_to="brands/",
        blank=True,
        null=True,
        validators=[validate_uploaded_image],
    )
    image_alt = models.CharField(max_length=180, blank=True)
    website_url = models.URLField(blank=True)
    sort_order = models.PositiveSmallIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ("sort_order", "name")
        verbose_name = "brand or partner"
        verbose_name_plural = "brands and partners"

    def __str__(self):
        return f"{self.site.name}: {self.name}"


class CustomerReview(models.Model):
    site = models.ForeignKey(Site, related_name="customer_reviews", on_delete=models.CASCADE)
    customer_name = models.CharField(max_length=100)
    service_name = models.CharField(max_length=120, blank=True)
    location = models.CharField(max_length=100, blank=True)
    quote = models.TextField()
    rating = models.PositiveSmallIntegerField(default=5, validators=[MinValueValidator(1), MaxValueValidator(5)])
    image = models.ImageField(
        upload_to="reviews/",
        blank=True,
        null=True,
        validators=[validate_uploaded_image],
    )
    image_alt = models.CharField(max_length=180, blank=True)
    sort_order = models.PositiveSmallIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ("sort_order", "id")

    def __str__(self):
        return f"{self.site.name}: {self.customer_name}"
