"""
Script to generate favicon files in multiple sizes from the school logo
"""
import os
from PIL import Image

# Paths
LOGO_PATH = r"d:\Master Junction\projects\school_cms\media\branding\images.jpg"
STATIC_DIR = r"d:\Master Junction\projects\school_cms\static"

# Create static directory if it doesn't exist
os.makedirs(STATIC_DIR, exist_ok=True)

# Open the source logo
logo = Image.open(LOGO_PATH)

# Convert to RGBA for transparency support
if logo.mode != 'RGBA':
    logo = logo.convert('RGBA')

# Make it square by cropping or padding
width, height = logo.size
size = max(width, height)

# Create a square canvas with transparent background
square_logo = Image.new('RGBA', (size, size), (255, 255, 255, 0))

# Paste the logo centered
offset = ((size - width) // 2, (size - height) // 2)
square_logo.paste(logo, offset)

# Generate PNG favicons
favicon_sizes = [
    (16, 'favicon-16x16.png'),
    (32, 'favicon-32x32.png'),
    (180, 'apple-touch-icon.png'),
    (192, 'android-chrome-192x192.png'),
    (512, 'android-chrome-512x512.png'),
    (150, 'mstile-150x150.png'),
]

for size_val, filename in favicon_sizes:
    resized = square_logo.resize((size_val, size_val), Image.Resampling.LANCZOS)
    output_path = os.path.join(STATIC_DIR, filename)
    resized.save(output_path, 'PNG')
    print(f"Created: {filename}")

# Generate ICO file with multiple sizes
ico_sizes = [(16, 16), (32, 32), (48, 48)]
ico_images = []
for ico_size in ico_sizes:
    resized = square_logo.resize(ico_size, Image.Resampling.LANCZOS)
    ico_images.append(resized)

# Save as ICO
ico_path = os.path.join(STATIC_DIR, 'favicon.ico')
ico_images[0].save(ico_path, format='ICO', sizes=ico_sizes)
print(f"Created: favicon.ico (multi-resolution)")

print("\n✅ All favicon files generated successfully!")
print(f"Location: {STATIC_DIR}")
