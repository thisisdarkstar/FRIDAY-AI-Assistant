"""
Gesture Detection Module
========================

This module provides a `GestureController` class that uses MediaPipe Hands to detect simple
hand gestures and map them to system actions (using PyAutoGUI).

Key Features:
- "X" Gesture (Crossing index fingers of two hands): Triggers Alt+F4 (Close App).
- Open Palm: Triggers Space (Play/Resume).
- Closed Fist: Triggers Space (Pause).

Dependencies:
- opencv-python
- mediapipe
- pyautogui

Usage:
    from backend.utils.gesture.gesture_detection import GestureController
    
    controller = GestureController()
    controller.run()
"""

import cv2
import mediapipe as mp
import pyautogui
import time
import math
import logging
from pathlib import Path
from typing import Optional, List, Union

# Setup Logger
def setup_logger():
    logger = logging.getLogger("GestureController")
    logger.setLevel(logging.INFO)
    
    # Define log directory: backend/utils/gesture/../../../logs -> backend/logs
    LOG_DIR = Path(__file__).resolve().parent.parent.parent / 'logs'
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    LOG_FILE = LOG_DIR / 'gesture.log'
    
    # Formatting
    formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
    
    # File Handler
    file_handler = logging.FileHandler(LOG_FILE, encoding='utf-8')
    file_handler.setFormatter(formatter)
    
    # Console Stream Handler
    stream_handler = logging.StreamHandler()
    stream_handler.setFormatter(formatter)
    
    # Prevent duplicate handlers
    if not logger.handlers:
        logger.addHandler(file_handler)
        logger.addHandler(stream_handler)
        
    return logger

logger = setup_logger()

class GestureController:
    """
    detects hand gestures from webcam feed and triggers system actions.
    """
    
    def __init__(self, camera_index: int = 0):
        """
        Initialize the GestureController.
        
        Args:
            camera_index: Index of the camera to use (default 0).
        """
        self.camera_index = camera_index
        
        # Initialize MediaPipe Hands
        self.mp_hands = mp.solutions.hands
        self.hands = self.mp_hands.Hands(
            static_image_mode=False,
            max_num_hands=2,
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5
        )
        self.mp_draw = mp.solutions.drawing_utils
        
        # State variables
        self.close_cooldown = 3.0
        self.last_close_time = 0
        
        self.last_gesture = "OPEN" # Default assumption
        self.gesture_cooldown = 1.0
        self.last_trigger_time = 0
        
        self.width = 640 
        self.height = 480

    def count_fingers(self, hand_landmarks) -> int:
        """
        Counts extended fingers (non-thumb) + thumb heuristic.
        """
        tips = [8, 12, 16, 20]
        pips = [6, 10, 14, 18]
        
        fingers = 0
        
        # Check 4 Fingers
        for tip, pip in zip(tips, pips):
            if hand_landmarks.landmark[tip].y < hand_landmarks.landmark[pip].y:
                fingers += 1
                
        # Thumb Check
        thumb_tip = hand_landmarks.landmark[4]
        thumb_ip = hand_landmarks.landmark[3]
        pinky_mcp = hand_landmarks.landmark[17]
        
        def dist(p1, p2):
            return math.hypot(p1.x - p2.x, p1.y - p2.y)
            
        # Check if thumb is extended away from palm
        if dist(thumb_tip, pinky_mcp) > dist(thumb_ip, pinky_mcp):
            fingers += 1
            
        return fingers

    def detect_video_gesture(self, hand_landmarks) -> str:
        """
        Determines if hand is 'OPEN' or 'CLOSED' based on finger count.
        
        Returns:
            str: "OPEN", "CLOSED", or "UNKNOWN"
        """
        count = self.count_fingers(hand_landmarks)
        if count >= 4:
            return "OPEN"
        elif count <= 1:
            return "CLOSED"
        return "UNKNOWN"

    def detect_x_gesture(self, landmarks_list: List, handedness_list: List) -> bool:
        """
        Detects if the two index fingers are crossed in an X shape.
        Uses 2D Line Segment Intersection algorithm.
        
        Args:
            landmarks_list: List of hand landmarks from MediaPipe results.
            handedness_list: List of handedness classification results.
            
        Returns:
            bool: True if X gesture is detected, False otherwise.
        """
        if len(landmarks_list) != 2:
            return False

        # 1. Check Handedness (Require 1 Left and 1 Right)
        # This prevents single-hand artifacts being detected as two hands
        if handedness_list:
            h1_label = handedness_list[0].classification[0].label
            h2_label = handedness_list[1].classification[0].label
            if h1_label == h2_label:
                return False

        # Helper function for distance
        def get_len(p1, p2):
            return math.hypot(p1.x - p2.x, p1.y - p2.y)

        # 2. Check Wrist Distance to ensure hands are distinct (not ghosting)
        wrist1 = landmarks_list[0].landmark[0]
        wrist2 = landmarks_list[1].landmark[0]
        if get_len(wrist1, wrist2) < 0.1:
            return False
            
        # Helper function for distance
        def get_len(p1, p2):
            return math.hypot(p1.x - p2.x, p1.y - p2.y)

        # Get coordinates for Index fingers
        # Hand 1
        h1 = landmarks_list[0]
        h1_mcp = h1.landmark[5]  # Index MCP (base of finger)
        h1_tip = h1.landmark[8]  # Index Tip
        
        # Hand 2
        h2 = landmarks_list[1]
        h2_mcp = h2.landmark[5]
        h2_tip = h2.landmark[8]
        
        # 1. Check if fingers are extended (not curled)
        len1 = get_len(h1_mcp, h1_tip)
        len2 = get_len(h2_mcp, h2_tip)
        
        # Minimum length threshold to ensure we have a finger to cross (not a fist)
        if len1 < 0.05 or len2 < 0.05:
            return False

        # 2. Check for Intersection using vector math
        # Algorithm: p + t r = q + u s
        px, py = h1_mcp.x, h1_mcp.y
        rx, ry = h1_tip.x - h1_mcp.x, h1_tip.y - h1_mcp.y
        
        qx, qy = h2_mcp.x, h2_mcp.y
        sx, sy = h2_tip.x - h2_mcp.x, h2_tip.y - h2_mcp.y
        
        def cross(vx, vy, wx, wy):
            return vx * wy - vy * wx
            
        r_cross_s = cross(rx, ry, sx, sy)
        
        # If parallel, ignore
        if r_cross_s == 0:
            return False
            
        t = cross(qx - px, qy - py, sx, sy) / r_cross_s
        u = cross(qx - px, qy - py, rx, ry) / r_cross_s
        
        # Check if intersection is within the segments
        if 0.0 <= t <= 1.0 and 0.0 <= u <= 1.0:
            return True
            
        return False

    def process_frame(self, img) -> tuple[any, str, tuple]:
        """
        Process a single image frame to detect gestures and perform actions.
        
        Args:
            img: The image frame (BGR) from OpenCV.
            
        Returns:
            tuple: (processed_image, status_message, status_color)
        """
        img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        results = self.hands.process(img_rgb)
        
        message = "Ready"
        color = (200, 200, 200)
        
        current_time = time.time()
        is_x_gesture = False
        
        if results.multi_hand_landmarks:
            for hand_lms in results.multi_hand_landmarks:
                self.mp_draw.draw_landmarks(img, hand_lms, self.mp_hands.HAND_CONNECTIONS)
                
                # Visual: Highlight Index Fingers
                h, w, c = img.shape
                p1 = hand_lms.landmark[5]
                p2 = hand_lms.landmark[8]
                cv2.line(img, (int(p1.x * w), int(p1.y * h)), (int(p2.x * w), int(p2.y * h)), (255, 0, 0), 2)

            # 1. Priority: Check for X Gesture (Alt+F4)
            if self.detect_x_gesture(results.multi_hand_landmarks, results.multi_handedness):
                is_x_gesture = True
                if current_time - self.last_close_time > self.close_cooldown:
                    logger.info("X Gesture Detected -> Alt+F4")
                    pyautogui.hotkey('alt', 'f4')
                    message = "App Closed"
                    color = (0, 0, 255)
                    self.last_close_time = current_time
            
            # 2. Secondary: Check for Play/Pause (Video)
            # Only if X gesture is NOT active
            if not is_x_gesture:
                # We check the first hand found for simplicity
                hand_lms = results.multi_hand_landmarks[0]
                vid_gesture = self.detect_video_gesture(hand_lms)
                
                if vid_gesture == "OPEN":
                    if self.last_gesture == "CLOSED" and (current_time - self.last_trigger_time > self.gesture_cooldown):
                        logger.info("Open Palm -> Resume (Space)")
                        pyautogui.press('space')
                        self.last_trigger_time = current_time
                        self.last_gesture = "OPEN"
                        message = "Resuming"
                        color = (0, 255, 0)
                    elif self.last_gesture != "OPEN":
                        self.last_gesture = "OPEN" # Sync state

                elif vid_gesture == "CLOSED":
                    if self.last_gesture == "OPEN" and (current_time - self.last_trigger_time > self.gesture_cooldown):
                        logger.info("Closed Fist -> Pause (Space)")
                        pyautogui.press('space')
                        self.last_trigger_time = current_time
                        self.last_gesture = "CLOSED"
                        message = "Pausing"
                        color = (0, 0, 255)
                    elif self.last_gesture != "CLOSED":
                        self.last_gesture = "CLOSED" # Sync state

        return img, message, color

    def run(self):
        """
        Starts the webcam loop and processes frames for gesture control.
        """
        cap = cv2.VideoCapture(self.camera_index)
        
        logger.info("Gesture Controller Started")
        logger.info("1. Cross Index Fingers -> Alt+F4 (Close App)")
        logger.info("2. Open Palm         -> Play Video")
        logger.info("3. Closed Fist       -> Pause Video")
        logger.info("Press 'q' to quit.")
        
        try:
            while True:
                success, img = cap.read()
                if not success:
                    logger.error("Failed to read camera frame.")
                    break
                
                # Flip image for mirror effect
                img = cv2.flip(img, 1) 
                
                # Process frame
                img, message, color = self.process_frame(img)
                
                # UI Overlay
                cv2.putText(img, f"Last Action: {message}", (10, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, color, 2)
                
                cv2.imshow("Gesture Controller", img)
                
                if cv2.waitKey(1) & 0xFF == ord('q'):
                    break
        finally:
            cap.release()
            cv2.destroyAllWindows()

if __name__ == "__main__":
    controller = GestureController()
    controller.run()
