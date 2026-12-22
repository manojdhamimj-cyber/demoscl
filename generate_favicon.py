
from PIL import Image, ImageDraw, ImageFont
import os

def create_favicon():
    # Ensure directory exists
    os.makedirs('static/images', exist_ok=True)
    
    # Create a 64x64 image with a blue background
    img = Image.new('RGB', (64, 64), color=(0, 82, 204))  # primary blue
    
    # Draw a circle
    d = ImageDraw.Draw(img)
    d.ellipse([10, 10, 54, 54], fill=(255, 152, 0), outline=None) # orange secondary
    
    # Save as PNG
    img.save('static/images/favicon.png')
    print("Favicon created at static/images/favicon.png")

if __name__ == "__main__":
    create_favicon()
