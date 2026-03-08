"""
Icon Setup Helper for Hangman Game
Downloads or prepares Flaticon hangman icons for use in the game
"""

import os
from PIL import Image, ImageDraw, ImageFont
import urllib.request

def create_placeholder_icons(output_dir="assets"):
    """
    Create placeholder hangman progression icons using PIL
    This generates basic stick figure hangman drawings
    """
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
    
    width, height = 200, 250
    colors = {"bg": (255, 255, 255), "line": (0, 0, 0), "face": (200, 0, 0)}
    
    stages = [
        # Stage 0 - head only
        lambda draw: draw.ellipse([80, 40, 120, 80], outline=colors["line"], width=2),
        
        # Stage 1 - body
        lambda draw: [
            draw.ellipse([80, 40, 120, 80], outline=colors["line"], width=2),
            draw.line([100, 80, 100, 140], fill=colors["line"], width=2)
        ],
        
        # Stage 2 - left arm
        lambda draw: [
            draw.ellipse([80, 40, 120, 80], outline=colors["line"], width=2),
            draw.line([100, 80, 100, 140], fill=colors["line"], width=2),
            draw.line([100, 100, 70, 110], fill=colors["line"], width=2)
        ],
        
        # Stage 3 - right arm
        lambda draw: [
            draw.ellipse([80, 40, 120, 80], outline=colors["line"], width=2),
            draw.line([100, 80, 100, 140], fill=colors["line"], width=2),
            draw.line([100, 100, 70, 110], fill=colors["line"], width=2),
            draw.line([100, 100, 130, 110], fill=colors["line"], width=2)
        ],
        
        # Stage 4 - left leg
        lambda draw: [
            draw.ellipse([80, 40, 120, 80], outline=colors["line"], width=2),
            draw.line([100, 80, 100, 140], fill=colors["line"], width=2),
            draw.line([100, 100, 70, 110], fill=colors["line"], width=2),
            draw.line([100, 100, 130, 110], fill=colors["line"], width=2),
            draw.line([100, 140, 80, 180], fill=colors["line"], width=2)
        ],
        
        # Stage 5 - right leg
        lambda draw: [
            draw.ellipse([80, 40, 120, 80], outline=colors["line"], width=2),
            draw.line([100, 80, 100, 140], fill=colors["line"], width=2),
            draw.line([100, 100, 70, 110], fill=colors["line"], width=2),
            draw.line([100, 100, 130, 110], fill=colors["line"], width=2),
            draw.line([100, 140, 80, 180], fill=colors["line"], width=2),
            draw.line([100, 140, 120, 180], fill=colors["line"], width=2)
        ],
        
        # Stage 6 - dead (X face)
        lambda draw: [
            draw.ellipse([80, 40, 120, 80], outline=colors["line"], width=2),
            draw.line([85, 55, 95, 65], fill=colors["line"], width=2),  # Left X
            draw.line([95, 55, 85, 65], fill=colors["line"], width=2),  # Left X
            draw.line([105, 55, 115, 65], fill=colors["line"], width=2),  # Right X
            draw.line([115, 55, 105, 65], fill=colors["line"], width=2),  # Right X
            draw.line([100, 80, 100, 140], fill=colors["line"], width=2),
            draw.line([100, 100, 70, 110], fill=colors["line"], width=2),
            draw.line([100, 100, 130, 110], fill=colors["line"], width=2),
            draw.line([100, 140, 80, 180], fill=colors["line"], width=2),
            draw.line([100, 140, 120, 180], fill=colors["line"], width=2)
        ]
    ]
    
    for i, stage in enumerate(stages):
        img = Image.new("RGB", (width, height), colors["bg"])
        draw = ImageDraw.Draw(img)
        
        # Draw gallows
        draw.rectangle([20, 20, 140, 230], outline=colors["line"], width=2)
        draw.line([140, 20, 160, 35], fill=colors["line"], width=2)  # rope
        
        # Draw stage
        stage(draw)
        
        # Save
        filepath = os.path.join(output_dir, f"hangman{i}.png")
        img.save(filepath)
        print(f"✓ Created {filepath}")

if __name__ == "__main__":
    try:
        from PIL import Image, ImageDraw
        print("Creating placeholder hangman icons...")
        create_placeholder_icons()
        print("\n✓ Placeholder icons created in 'assets/' folder!")
        print("  You can replace these with Flaticon icons if desired.")
    except ImportError:
        print("❌ PIL not found. Install with: pip install pillow")
        print("   After installation, run: python setup_icons.py")
