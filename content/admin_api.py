import json

from django.contrib.auth import authenticate, login, logout
from django.http import JsonResponse
from django.middleware.csrf import get_token
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_protect, ensure_csrf_cookie
from django.views.decorators.http import require_GET, require_POST
from rest_framework import serializers, viewsets
from rest_framework import mixins
from rest_framework.permissions import BasePermission
from rest_framework.parsers import FormParser, JSONParser, MultiPartParser
from rest_framework.authentication import SessionAuthentication

from .models import Banner, Category, CustomerReview, PartnerBrand, ServiceCard, Site, SiteSection, Subcategory


class IsActiveSuperuser(BasePermission):
    message = "Only an active G&H Ventures superuser can manage website content."

    def has_permission(self, request, view):
        user = request.user
        return bool(user and user.is_authenticated and user.is_active and user.is_superuser)


class AdminModelSerializer(serializers.ModelSerializer):
    image_url = serializers.SerializerMethodField()

    def to_internal_value(self, data):
        data = data.copy()
        for name, field in self.fields.items():
            if getattr(field, "allow_null", False) and data.get(name) == "":
                data[name] = None
        return super().to_internal_value(data)

    def get_image_url(self, obj):
        image = getattr(obj, "image", None)
        if not image:
            return None
        request = self.context.get("request")
        return request.build_absolute_uri(image.url) if request else image.url


class AdminSiteSerializer(AdminModelSerializer):
    logo_url = serializers.SerializerMethodField()
    hero_image_url = serializers.SerializerMethodField()

    class Meta:
        model = Site
        fields = "__all__"
        read_only_fields = ("created_at", "updated_at")

    def get_logo_url(self, obj):
        return self._url_for(obj.logo)

    def get_hero_image_url(self, obj):
        return self._url_for(obj.hero_image)

    def _url_for(self, image):
        if not image:
            return None
        request = self.context.get("request")
        return request.build_absolute_uri(image.url) if request else image.url


class AdminCategorySerializer(AdminModelSerializer):
    slug = serializers.SlugField(required=False, allow_blank=True)

    class Meta:
        model = Category
        fields = "__all__"


class AdminSubcategorySerializer(AdminModelSerializer):
    slug = serializers.SlugField(required=False, allow_blank=True)

    class Meta:
        model = Subcategory
        fields = "__all__"

    def validate(self, attrs):
        category = attrs.get("category", getattr(self.instance, "category", None))
        parent = attrs.get("parent", getattr(self.instance, "parent", None))
        if parent and category and parent.category_id != category.id:
            raise serializers.ValidationError({"parent": "Choose a parent from the same category."})
        ancestor = parent
        while ancestor:
            if self.instance and ancestor.pk == self.instance.pk:
                raise serializers.ValidationError({"parent": "A service group cannot be nested inside itself."})
            ancestor = ancestor.parent
        return attrs


class AdminServiceCardSerializer(AdminModelSerializer):
    slug = serializers.SlugField(required=False, allow_blank=True)

    class Meta:
        model = ServiceCard
        fields = "__all__"


class AdminBannerSerializer(AdminModelSerializer):
    class Meta:
        model = Banner
        fields = "__all__"

    def validate(self, attrs):
        site = attrs.get("site", getattr(self.instance, "site", None))
        category = attrs.get("category", getattr(self.instance, "category", None))
        placement = attrs.get("placement", getattr(self.instance, "placement", Banner.Placement.HERO))
        if category and site and category.site_id != site.id:
            raise serializers.ValidationError({"category": "Choose a category from the selected website."})
        if placement == Banner.Placement.CATEGORY and not category:
            raise serializers.ValidationError({"category": "Choose the category for this feature banner."})
        return attrs


class AdminSiteSectionSerializer(AdminModelSerializer):
    class Meta:
        model = SiteSection
        fields = "__all__"


class AdminPartnerBrandSerializer(AdminModelSerializer):
    class Meta:
        model = PartnerBrand
        fields = "__all__"


class AdminCustomerReviewSerializer(AdminModelSerializer):
    rating = serializers.IntegerField(min_value=1, max_value=5)

    class Meta:
        model = CustomerReview
        fields = "__all__"


class SuperuserModelViewSet(viewsets.ModelViewSet):
    authentication_classes = (SessionAuthentication,)
    permission_classes = (IsActiveSuperuser,)
    parser_classes = (MultiPartParser, FormParser, JSONParser)


class AdminSiteViewSet(mixins.UpdateModelMixin, viewsets.ReadOnlyModelViewSet):
    authentication_classes = (SessionAuthentication,)
    permission_classes = (IsActiveSuperuser,)
    queryset = Site.objects.all()
    serializer_class = AdminSiteSerializer


class AdminCategoryViewSet(SuperuserModelViewSet):
    queryset = Category.objects.select_related("site").all()
    serializer_class = AdminCategorySerializer


class AdminSubcategoryViewSet(SuperuserModelViewSet):
    queryset = Subcategory.objects.select_related("category", "parent").all()
    serializer_class = AdminSubcategorySerializer


class AdminServiceCardViewSet(SuperuserModelViewSet):
    queryset = ServiceCard.objects.select_related("subcategory", "subcategory__category").all()
    serializer_class = AdminServiceCardSerializer


class AdminBannerViewSet(SuperuserModelViewSet):
    queryset = Banner.objects.select_related("site", "category").all()
    serializer_class = AdminBannerSerializer


class AdminSiteSectionViewSet(SuperuserModelViewSet):
    queryset = SiteSection.objects.select_related("site").all()
    serializer_class = AdminSiteSectionSerializer


class AdminPartnerBrandViewSet(SuperuserModelViewSet):
    queryset = PartnerBrand.objects.select_related("site").all()
    serializer_class = AdminPartnerBrandSerializer


class AdminCustomerReviewViewSet(SuperuserModelViewSet):
    queryset = CustomerReview.objects.select_related("site").all()
    serializer_class = AdminCustomerReviewSerializer


@require_GET
@ensure_csrf_cookie
def csrf_token(request):
    return JsonResponse({"csrfToken": get_token(request)})


@require_GET
def admin_session(request):
    user = request.user
    authenticated = bool(user.is_authenticated and user.is_active and user.is_superuser)
    return JsonResponse({
        "authenticated": authenticated,
        "username": user.get_username() if authenticated else None,
    })


@require_POST
@ensure_csrf_cookie
@csrf_protect
def admin_login(request):
    try:
        payload = json.loads(request.body or b"{}")
    except (json.JSONDecodeError, UnicodeDecodeError):
        return JsonResponse({"detail": "Invalid login request."}, status=400)
    user = authenticate(
        request,
        username=str(payload.get("username", "")).strip(),
        password=str(payload.get("password", "")),
    )
    if not user or not user.is_active or not user.is_superuser:
        return JsonResponse({"detail": "Invalid superuser credentials."}, status=401)
    login(request, user)
    return JsonResponse({"authenticated": True, "username": user.get_username()})


@require_POST
@csrf_protect
def admin_logout(request):
    logout(request)
    return JsonResponse({"authenticated": False})
