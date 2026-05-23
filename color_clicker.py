import pyautogui
import cv2
import numpy as np
from PIL import ImageGrab
import time
import subprocess
import sys

# Configuration
TARGET_COLORS = [(0, 255, 0), (255, 0, 0)]  # Green and Red
COLOR_TOLERANCE = 30  # How close the color needs to match (0-255)
CLICK_DELAY = 1.75  # Delay between clicks in seconds (1.5-2 seconds)

def install_requirements():
    """Install required packages if not already installed"""
    required_packages = ['pyautogui', 'opencv-python', 'pillow', 'numpy']
    
    print("Checking and installing required packages...")
    for package in required_packages:
        try:
            __import__(package.replace('-', '_'))
            print(f"✓ {package} is already installed")
        except ImportError:
            print(f"Installing {package}...")
            subprocess.check_call([sys.executable, "-m", "pip", "install", package])
            print(f"✓ {package} installed successfully")
    
    print("-" * 40)

def get_color_mask(image, target_colors, tolerance):
    """Create a mask for pixels matching any of the target colors"""
    img_array = np.array(image)
    img_bgr = cv2.cvtColor(img_array, cv2.COLOR_RGB2BGR)
    
    mask = None
    for target_color in target_colors:
        lower = np.array([max(0, c - tolerance) for c in target_color[::-1]])
        upper = np.array([min(255, c + tolerance) for c in target_color[::-1]])
        color_mask = cv2.inRange(img_bgr, lower, upper)
        
        if mask is None:
            mask = color_mask
        else:
            mask = cv2.bitwise_or(mask, color_mask)
    
    return mask

def find_colored_boxes(mask, min_area=100):
    """Find contours of colored boxes in the mask"""
    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    
    boxes = []
    for contour in contours:
        area = cv2.contourArea(contour)
        if area > min_area:
            x, y, w, h = cv2.boundingRect(contour)
            center_x = x + w // 2
            center_y = y + h // 2
            boxes.append((center_x, center_y, area))
    
    return boxes

def click_colored_boxes(target_colors, tolerance=30, min_area=100, click_delay=1.75):
    """Main function to detect and click colored boxes"""
    print("\n" + "=" * 40)
    print("COLOR CLICKER STARTED!")
    print("=" * 40)
    print(f"Target Colors (RGB): Green {target_colors[0]}, Red {target_colors[1]}")
    print(f"Click Delay: {click_delay} seconds")
    print(f"Color Tolerance: {tolerance}")
    print("\nPress CTRL+C to stop")
    print("=" * 40 + "\n")
    
    try:
        while True:
            # Capture screen
            screenshot = ImageGrab.grab()
            
            # Get color mask
            mask = get_color_mask(screenshot, target_colors, tolerance)
            
            # Find boxes
            boxes = find_colored_boxes(mask, min_area)
            
            if boxes:
                print(f"Found {len(boxes)} box(es)")
                for i, (x, y, area) in enumerate(boxes):
                    print(f"  Box {i+1}: Position ({x}, {y}), Area: {area}")
                    pyautogui.click(x, y)
                    time.sleep(click_delay)
            
            time.sleep(0.2)  # Check every 200ms
            
    except KeyboardInterrupt:
        print("\n" + "=" * 40)
        print("Clicker stopped by user")
        print("=" * 40)

if __name__ == "__main__":
    # Install packages first
    install_requirements()
    
    # Start the clicker
    click_colored_boxes(TARGET_COLORS, tolerance=COLOR_TOLERANCE, min_area=100, click_delay=CLICK_DELAY)
