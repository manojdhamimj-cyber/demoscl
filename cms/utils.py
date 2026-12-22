import sys
from PIL import Image
from io import BytesIO
from django.core.files.uploadedfile import InMemoryUploadedFile

def compress_image(image_field, max_dimension=1920, quality=80, size_threshold_mb=1.0):
    """
    Resizes and compresses an image field.
    
    Args:
        image_field: The ImageField instance to compress.
        max_dimension: Maximum width or height of the image.
        quality: JPEG compression quality (1-100).
        size_threshold_mb: Only compress if file size is strictly greater than this (in MB).
    """
    if not image_field:
        return

    # Check if the image size exceeds the threshold
    # Multiply by 1024*1024 to convert MB to bytes
    try:
        if image_field.size <= size_threshold_mb * 1024 * 1024:
            return image_field # Skip compression if it's already small
    except Exception:
        pass # If we can't get the size, proceed with processing anyway

    # Check if the image has changed or is new
    # This check is usually handled by the model.save() logic to avoid double compression
    
    img = Image.open(image_field)
    
    # Identify image format
    img_format = img.format if img.format else 'JPEG'
    if img_format == 'MPO':
        img_format = 'JPEG'
        
    # Maintain aspect ratio and resize if necessary
    width, height = img.size
    if width > max_dimension or height > max_dimension:
        if width > height:
            new_width = max_dimension
            new_height = int(height * (max_dimension / width))
        else:
            new_height = max_dimension
            new_width = int(width * (max_dimension / height))
        
        # Use Lanczos resampling for best quality (fallback if not available)
        resample_filter = getattr(Image, 'LANCZOS', Image.BICUBIC)
        img = img.resize((new_width, new_height), resample_filter)

    # Convert to RGB if necessary (e.g. for PNG with transparency being saved as JPEG)
    if img.mode in ('RGBA', 'P') and img_format in ('JPEG', 'JPG'):
        img = img.convert('RGB')
    elif img.mode == 'RGBA' and img_format == 'PNG':
        # Keep RGBA for PNGs
        pass
    elif img.mode != 'RGB':
        img = img.convert('RGB')

    # Save to a BytesIO object
    output = BytesIO()
    
    # Save parameters
    save_kwargs = {'format': img_format, 'quality': quality, 'optimize': True}
    if img_format == 'PNG':
        save_kwargs.pop('quality')  # PNG doesn't use quality parameter
    
    img.save(output, **save_kwargs)
    output.seek(0)

    # Create a new InMemoryUploadedFile to replace the original
    new_image = InMemoryUploadedFile(
        output,
        'ImageField',
        image_field.name,
        f'image/{img_format.lower()}',
        sys.getsizeof(output),
        None
    )
    
    return new_image
