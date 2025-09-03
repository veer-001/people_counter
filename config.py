import os

class Config:
    # YOLO model settings
    YOLO_MODEL = "yolov8n.pt"
    CONFIDENCE_THRESHOLD = 0.5
    CLASS_IDS = [0]  # Person class
    
    # Camera settings
    CAMERA_SOURCE = 0  # Default webcam
    
    # Data storage
    DATA_DIR = "data"
    HISTORY_FILE = os.path.join(DATA_DIR, "people_history.json")
    
    # Display settings
    DISPLAY_WIDTH = 1024
    DISPLAY_HEIGHT = 768
    SHOW_FPS = True
    
    # UI Colors (BGR format)
    UI_COLORS = {
        'background': (40, 40, 40),
        'primary': (0, 150, 255),
        'secondary': (0, 255, 150),
        'text': (255, 255, 255),
        'highlight': (255, 50, 50)
    }
    
    # UI Settings (font will be set in main code)
    UI_FONT_NAME = "HERSHEY_DUPLEX"
    UI_FONT_SCALE = 0.8
    UI_FONT_THICKNESS = 2
    UI_PADDING = 20
    UI_BORDER_RADIUS = 15