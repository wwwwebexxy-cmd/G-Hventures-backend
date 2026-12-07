import warnings

from PIL import Image, UnidentifiedImageError
from django.core.exceptions import ValidationError


MAX_IMAGE_BYTES = 5 * 1024 * 1024
ALLOWED_IMAGE_FORMATS = {"JPEG", "PNG", "WEBP"}


def validate_uploaded_image(upload):
    if not upload:
        return
    if upload.size > MAX_IMAGE_BYTES:
        raise ValidationError("Image files must be 5 MB or smaller.")

    original_position = upload.tell() if hasattr(upload, "tell") else 0
    try:
        upload.seek(0)
        with warnings.catch_warnings():
            warnings.simplefilter("error", Image.DecompressionBombWarning)
            with Image.open(upload) as image:
                if image.format not in ALLOWED_IMAGE_FORMATS:
                    raise ValidationError("Upload a JPEG, PNG, or WebP image.")
                if image.width * image.height > 20_000_000:
                    raise ValidationError("Images must be 20 megapixels or smaller.")
                image.verify()
    except (
        UnidentifiedImageError,
        OSError,
        ValueError,
        Image.DecompressionBombError,
        Image.DecompressionBombWarning,
    ) as exc:
        raise ValidationError("The uploaded file is not a valid image.") from exc
    finally:
        upload.seek(original_position)
