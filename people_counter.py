import cv2
import time
import numpy as np
from ultralytics import YOLO
from config import Config
from utils import update_history, load_history

class PeopleCounter:
    def __init__(self):
        # Set font based on config
        self.UI_FONT = getattr(cv2, f"FONT_{Config.UI_FONT_NAME}")
        
        # Initialize model and camera
        self.model = YOLO(Config.YOLO_MODEL)
        self.cap = cv2.VideoCapture(Config.CAMERA_SOURCE)
        
        if not self.cap.isOpened():
            raise ValueError("Cannot open webcam. Try CAMERA_SOURCE = 1 or 2 if 0 doesn't work")
            
        # Tracking variables
        self.current_count = 0
        self.max_count = 0
        self.fps = 0
        self.frame_count = 0
        self.start_time = time.time()
        
        # Load history
        self.history = load_history()
        self.max_count = self.history.get("total_count", 0)
        
        # UI Elements
        self.initialize_ui()

    def initialize_ui(self):
        """Create UI elements positions and sizes"""
        # Main display area
        self.video_rect = (20, 20, Config.DISPLAY_WIDTH-400, Config.DISPLAY_HEIGHT-40)
        
        # Side panel
        self.side_panel = (
            Config.DISPLAY_WIDTH-360, 20, 
            340, Config.DISPLAY_HEIGHT-40
        )
        
        # UI components positions
        self.stats_pos = (self.side_panel[0] + 20, self.side_panel[1] + 40)
        self.history_pos = (self.side_panel[0] + 20, self.side_panel[1] + 180)
        self.graph_pos = (self.side_panel[0] + 20, self.side_panel[1] + 320)
        self.graph_size = (300, 150)

    def count_people(self, frame):
        """Detect and count people in frame"""
        results = self.model(frame, verbose=False)
        count = 0
        
        for result in results:
            for box in result.boxes:
                if box.cls[0] == 0 and box.conf[0] >= Config.CONFIDENCE_THRESHOLD:
                    count += 1
                    
        return count, results[0].plot()

    def draw_ui(self, frame):
        """Draw all UI elements"""
        # Create blank frame with background color
        display_frame = np.zeros((Config.DISPLAY_HEIGHT, Config.DISPLAY_WIDTH, 3), 
                               dtype=np.uint8)
        display_frame[:] = Config.UI_COLORS['background']
        
        # Draw video feed (resized to video_rect)
        video_frame = cv2.resize(frame, 
                               (self.video_rect[2], self.video_rect[3]))
        display_frame[
            self.video_rect[1]:self.video_rect[1]+self.video_rect[3],
            self.video_rect[0]:self.video_rect[0]+self.video_rect[2]
        ] = video_frame
        
        # Draw side panel with rounded corners
        self.draw_rounded_rect(display_frame, self.side_panel, 
                              Config.UI_COLORS['primary'])
        
        # Draw statistics
        self.draw_stats(display_frame)
        
        # Draw history graph
        self.draw_history_graph(display_frame)
        
        return display_frame

    def draw_rounded_rect(self, frame, rect, color):
        """Draw rectangle with rounded corners"""
        x, y, w, h = rect
        radius = Config.UI_BORDER_RADIUS
        # Draw main rectangle
        cv2.rectangle(frame, (x + radius, y), (x + w - radius, y + h), color, -1)
        cv2.rectangle(frame, (x, y + radius), (x + w, y + h - radius), color, -1)
        # Draw rounded corners
        cv2.circle(frame, (x + radius, y + radius), radius, color, -1)
        cv2.circle(frame, (x + w - radius, y + radius), radius, color, -1)
        cv2.circle(frame, (x + radius, y + h - radius), radius, color, -1)
        cv2.circle(frame, (x + w - radius, y + h - radius), radius, color, -1)

    def draw_stats(self, frame):
        """Draw statistics panel"""
        stats = [
            f"Current: {self.current_count}",
            f"Today's Max: {self.max_count}",
            f"All-Time Max: {self.history.get('total_count', 0)}",
            f"FPS: {int(self.fps)}",
            f"Runtime: {int(time.time() - self.start_time)}s"
        ]
        
        for i, stat in enumerate(stats):
            cv2.putText(frame, stat, 
                       (self.stats_pos[0], self.stats_pos[1] + i*40),
                       self.UI_FONT, Config.UI_FONT_SCALE, 
                       Config.UI_COLORS['text'], Config.UI_FONT_THICKNESS)

    def draw_history_graph(self, frame):
        """Draw simple history graph"""
        if not self.history.get('visits') or len(self.history['visits']) < 2:
            return
            
        # Get last 20 counts
        counts = [entry['count'] for entry in self.history['visits']][-20:]
        max_val = max(counts) if max(counts) > 0 else 1
        
        # Create graph canvas
        graph_canvas = np.zeros((self.graph_size[1], self.graph_size[0], 3), dtype=np.uint8)
        graph_canvas[:] = Config.UI_COLORS['background']
        
        # Calculate points
        points = []
        for i, count in enumerate(counts):
            x = int((i / (len(counts)-1)) * (self.graph_size[0]-1))
            y = int((1 - count/max_val) * (self.graph_size[1]-1))
            points.append((x, y))
        
        # Draw graph line
        for i in range(1, len(points)):
            cv2.line(graph_canvas, points[i-1], points[i], Config.UI_COLORS['secondary'], 2)
        
        # Add graph to frame
        frame[
            self.graph_pos[1]:self.graph_pos[1]+self.graph_size[1],
            self.graph_pos[0]:self.graph_pos[0]+self.graph_size[0]
        ] = graph_canvas
        
        # Add graph title
        cv2.putText(frame, "Recent History", 
                   (self.graph_pos[0], self.graph_pos[1]-10),
                   self.UI_FONT, Config.UI_FONT_SCALE*0.7, 
                   Config.UI_COLORS['text'], Config.UI_FONT_THICKNESS)

    def run(self):
        prev_time = time.time()
        
        try:
            while True:
                ret, frame = self.cap.read()
                if not ret:
                    print("Failed to capture frame")
                    break

                # Count people
                self.current_count, processed_frame = self.count_people(frame)
                self.max_count = max(self.max_count, self.current_count)
                
                # Update history every 5 seconds
                if time.time() - prev_time > 5:
                    update_history(self.current_count)
                    self.history = load_history()
                    prev_time = time.time()
                
                # Calculate FPS
                self.frame_count += 1
                self.fps = self.frame_count / (time.time() - self.start_time)
                
                # Draw UI
                display_frame = self.draw_ui(processed_frame)
                
                # Show frame
                cv2.imshow('People Counter', display_frame)
                
                # Exit on 'q' key
                if cv2.waitKey(1) & 0xFF == ord('q'):
                    break

        finally:
            self.cap.release()
            cv2.destroyAllWindows()
            update_history(self.current_count)

if __name__ == "__main__":
    counter = PeopleCounter()
    counter.run()