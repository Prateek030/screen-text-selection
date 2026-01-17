# Screen Region OCR & Auto-Type Script - MANUAL SELECTION MODE (FIXED)
# Click and drag to select regions, then specify typing positions line-by-line

import pyautogui
import pytesseract
from PIL import Image
import time
import sys
import mss
import pyperclip

# ============================================
# CONFIGURATION
# ============================================

pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
OCR_LANGUAGE = 'eng'
OCR_CONFIG = '--psm 6'
TYPE_DELAY = 0.3

# Disable PyAutoGUI failsafe for manual selection (re-enable later)
pyautogui.FAILSAFE = False

# ============================================
# FIXED MANUAL SELECTION FUNCTIONS
# ============================================

def select_screen_region():
    """
    FIXED: Let user manually select region using mouse drag.
    Returns: (left, top, width, height) or None
    """
    print("\n" + "="*60)
    print("🖱️  MANUAL REGION SELECTION")
    print("="*60)
    print("INSTRUCTIONS:")
    print("1. Position mouse at TOP-LEFT corner")
    print("2. PRESS AND HOLD LEFT MOUSE BUTTON")
    print("3. DRAG to BOTTOM-RIGHT corner") 
    print("4. RELEASE mouse button")
    print("Press ESCAPE to cancel")
    print()
    
    def on_drag():
        """Wait for drag gesture"""
        # Listen for mouse events
        import mouse
        while True:
            # Wait for left button press
            mouse.wait(button='left', press=True)
            start_x, start_y = pyautogui.position()
            print(f"✓ Drag started at: ({start_x}, {start_y})")
            
            # Wait for release
            mouse.wait(button='left', release=True)
            end_x, end_y = pyautogui.position()
            print(f"✓ Drag ended at: ({end_x}, {end_y})")
            
            # Calculate region
            left = min(start_x, end_x)
            top = min(start_y, end_y)
            width = abs(end_x - start_x)
            height = abs(end_y - start_y)
            
            if width > 5 and height > 5:  # Valid selection
                print(f"✅ VALID REGION: {left}, {top}, {width}x{height}")
                return (left, top, width, height)
            else:
                print("❌ Too small, try again")
    
    try:
        return on_drag()
    except KeyboardInterrupt:
        print("\n❌ Cancelled")
        return None

def simple_select_region():
    """
    SIMPLIFIED VERSION: Click 2 points (easier, more reliable)
    """
    print("\n" + "="*50)
    print("🖱️ SIMPLE 2-CLICK SELECTION")
    print("="*50)
    print("1. Click TOP-LEFT corner")
    print("2. Click BOTTOM-RIGHT corner")
    print()
    
    points = []
    for i in range(2):
        print(f"Point {i+1}/2 - Click in {3-i} seconds...")
        time.sleep(3)
        x, y = pyautogui.position()
        print(f"Point {i+1}: ({x}, {y})")
        points.append((x, y))
    
    x1, y1 = points[0]
    x2, y2 = points[1]
    
    left = min(x1, x2)
    top = min(y1, y2)
    width = abs(x2 - x1)
    height = abs(y2 - y1)
    
    print(f"✅ Region: {left}, {top}, {width}x{height}")
    return (left, top, width, height)

def select_typing_position():
    """Click once to select typing position"""
    print("\n" + "-"*40)
    print("📝 SELECT TYPING FIELD")
    print("-"*40)
    print("Click on the field to type into (3 seconds)...")
    time.sleep(3)
    
    x, y = pyautogui.position()
    print(f"✅ Typing field: ({x}, {y})")
    return (x, y)

# ============================================
# OCR & PROCESSING (unchanged)
# ============================================

def capture_screen_region(left, top, width, height):
    """Fast screenshot"""
    try:
        screenshot = pyautogui.screenshot(region=(left, top, width, height))
        return screenshot
    except:
        return Image.new('RGB', (width, height), color='white')

def extract_lines_ocr(image):
    """Extract and clean text lines"""
    try:
        text = pytesseract.image_to_string(image, lang=OCR_LANGUAGE, config=OCR_CONFIG)
        lines = [line.strip() for line in text.split('\n') if line.strip()]
        print(f"\n📄 Extracted {len(lines)} lines:")
        for i, line in enumerate(lines, 1):
            print(f"   {i}. '{line}'")
        return lines
    except Exception as e:
        print(f"❌ OCR failed: {e}")
        return []

def type_line_to_position(text, x, y):
    """Click position and type text"""
    try:
        pyautogui.click(x, y)
        time.sleep(TYPE_DELAY)
        
        # Reliable clipboard method
        pyperclip.copy(text)
        pyautogui.hotkey('ctrl', 'v')
        
        print(f"✅ Typed: '{text}'")
        return True
    except Exception as e:
        print(f"❌ Typing failed: {e}")
        return False

# ============================================
# MAIN WORKFLOW
# ============================================

def process_region():
    """Process one region interactively"""
    
    # STEP 1: Select region (use simple 2-click method)
    print("\n🎯 SELECTING SOURCE REGION")
    region = simple_select_region()  # Fixed reliable method
    if not region:
        return False
    
    left, top, width, height = region
    
    # STEP 2: Capture
    print("\n📸 Capturing...")
    image = capture_screen_region(left, top, width, height)
    image.save('selected_region.png')
    print("💾 Saved: selected_region.png")
    
    # STEP 3: OCR
    lines = extract_lines_ocr(image)
    if not lines:
        return False
    
    # STEP 4: Type each line
    for i, line in enumerate(lines, 1):
        print(f"\n--- LINE {i}/{len(lines)} ---")
        
        # Select typing position for this line
        position = select_typing_position()
        if position:
            x, y = position
            success = type_line_to_position(line, x, y)
            if not success:
                print("⚠️  Continuing to next line...")
    
    return True

def main():
    """Main loop"""
    print("🔥 SCREEN OCR - MANUAL INTERACTIVE MODE")
    print("=" * 60)
    
    while True:
        try:
            success = process_region()
            if success:
                print("\n🎉 Region completed successfully!")
            
            cont = input("\nProcess another region? (y/n): ").lower()
            if cont not in ['y', 'yes']:
                break
                
        except KeyboardInterrupt:
            print("\n👋 Goodbye!")
            break
    
    pyautogui.FAILSAFE = True

if __name__ == "__main__":
    main()
