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
import numpy as np
from pathlib import Path
from typing import List
from ctypes import cast, POINTER
from comtypes import CLSCTX_ALL
from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume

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
            min_detection_confidence=0.7, # Increased confidence
            min_tracking_confidence=0.7
        )
        self.mp_draw = mp.solutions.drawing_utils
        
        # State variables
        self.close_cooldown = 3.0
        self.last_close_time = 0
        
        self.last_gesture = "UNKNOWN"
        self.gesture_cooldown = 0.5 # faster response
        self.last_trigger_time = 0
        
        self.width = 640 
        self.height = 480
        
        # Gesture Consistency Buffer
        self.current_gesture_buffer = []
        self.BUFFER_SIZE = 5 # Number of frames for stability
        
        # Volume Control Initialization
        self.volume_bar = 400
        self.volume_per = 0
        self.volume_control_active = False # State tracker
        
        try:
            # Fixed for newer pycaw / specific environment wrappers
            devices = AudioUtilities.GetSpeakers()
            # Try to get EndpointVolume directly if it's a wrapper, or activate if it's a device enumerator
            if hasattr(devices, 'EndpointVolume'):
                self.volume = devices.EndpointVolume
            else:
                interface = devices.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
                self.volume = cast(interface, POINTER(IAudioEndpointVolume))
                
            self.vol_range = self.volume.GetVolumeRange() # (-65.25, 0.0, 0.03125)
            self.min_vol = self.vol_range[0]
            self.max_vol = self.vol_range[1]
        except Exception as e:
            logger.error(f"Failed to initialize audio: {e}")
            self.volume = None

    def get_finger_status(self, hand_landmarks) -> List[bool]:
        """
        Returns a list of booleans representing if each finger is extended.
        Order: [Thumb, Index, Middle, Ring, Pinky]
        True = Extended, False = Curled
        """
        fingers = []
        
        # Thumb Check
        # Thumb is complex; usually we check if tip is to the right/left of IP joint relative to palm 
        # But simpler: check distance from pinky base
        thumb_tip = hand_landmarks.landmark[4]
        thumb_ip = hand_landmarks.landmark[3]
        pinky_mcp = hand_landmarks.landmark[17]
        
        def dist(p1, p2):
            return math.hypot(p1.x - p2.x, p1.y - p2.y)
            
        # If thumb tip is further from pinky base than IP joint -> Extended
        if dist(thumb_tip, pinky_mcp) > dist(thumb_ip, pinky_mcp):
            fingers.append(True)
        else:
            fingers.append(False)
            
        # 4 Fingers Check (Tips higher than PIPs)
        # Note: Y coordinates go DOWN in image space. So Tip < PIP means "Above" (Extended Up)
        # However, this breaks if hand is inverted.
        # More robust: Distance from wrist.
        wrist = hand_landmarks.landmark[0]
        
        tips = [8, 12, 16, 20]
        pips = [6, 10, 14, 18]
        
        for tip_idx, pip_idx in zip(tips, pips):
            tip = hand_landmarks.landmark[tip_idx]
            pip = hand_landmarks.landmark[pip_idx]
            
            # If Tip is further from wrist than PIP -> Extended
            if dist(tip, wrist) > dist(pip, wrist):
                fingers.append(True)
            else:
                fingers.append(False)
                
        return fingers

    def detect_gesture_mode(self, fingers: List[bool]) -> str:
        """
        Classifies the hand state into one of the known modes.
        fingers: [Thumb, Index, Middle, Ring, Pinky]
        """
        # Volume Mode: Index UP, Middle/Ring/Pinky DOWN. Thumb can be anything (used for distance).
        # We enforce strictly that M, R, P are DOWN.
        if fingers[1] and not fingers[2] and not fingers[3] and not fingers[4]:
            return "VOLUME_MODE"
            
        # Open Palm: All 4 fingers UP (Thumb optional but usually up)
        # Let's say at least 4 fingers total need to be up
        if fingers.count(True) >= 4:
            return "OPEN"
            
        # Closed Fist: At most 1 finger UP (maybe thumb or just index curled too)
        # Strict closed: 0 or 1 finger
        if fingers.count(True) <= 1:
            return "CLOSED"
            
        return "UNKNOWN"

    def detect_x_gesture(self, landmarks_list: List, handedness_list: List) -> bool:
        """
        Detects if the two index fingers are crossed in an X shape.
        """
        if len(landmarks_list) != 2:
            return False

        # 1. Check Handedness
        if handedness_list:
            h1_label = handedness_list[0].classification[0].label
            h2_label = handedness_list[1].classification[0].label
            if h1_label == h2_label:
                return False

        def get_len(p1, p2):
            return math.hypot(p1.x - p2.x, p1.y - p2.y)

        # 2. Check Wrist Distance
        wrist1 = landmarks_list[0].landmark[0]
        wrist2 = landmarks_list[1].landmark[0]
        if get_len(wrist1, wrist2) < 0.1:
            return False

        # Hand 1
        h1 = landmarks_list[0]
        h1_mcp = h1.landmark[5]
        h1_tip = h1.landmark[8]
        
        # Hand 2
        h2 = landmarks_list[1]
        h2_mcp = h2.landmark[5]
        h2_tip = h2.landmark[8]
        
        # Check extensions
        if get_len(h1_mcp, h1_tip) < 0.05 or get_len(h2_mcp, h2_tip) < 0.05:
            return False

        # Intersection
        px, py = h1_mcp.x, h1_mcp.y
        rx, ry = h1_tip.x - h1_mcp.x, h1_tip.y - h1_mcp.y
        qx, qy = h2_mcp.x, h2_mcp.y
        sx, sy = h2_tip.x - h2_mcp.x, h2_tip.y - h2_mcp.y
        
        def cross(vx, vy, wx, wy): return vx * wy - vy * wx
        r_cross_s = cross(rx, ry, sx, sy)
        
        if r_cross_s == 0: return False
            
        t = cross(qx - px, qy - py, sx, sy) / r_cross_s
        u = cross(qx - px, qy - py, rx, ry) / r_cross_s
        
        return 0.0 <= t <= 1.0 and 0.0 <= u <= 1.0

    def process_frame(self, img) -> tuple[any, str, tuple]:
        img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        results = self.hands.process(img_rgb)
        
        message = "Ready"
        color = (200, 200, 200)
        current_time = time.time()
        
        h, w, c = img.shape
        
        if results.multi_hand_landmarks:
            for hand_lms in results.multi_hand_landmarks:
                self.mp_draw.draw_landmarks(img, hand_lms, self.mp_hands.HAND_CONNECTIONS)

            # ----------------------------------------------------
            # 1. PRIORITY: X GESTURE (Close App)
            # ----------------------------------------------------
            if self.detect_x_gesture(results.multi_hand_landmarks, results.multi_handedness):
                if current_time - self.last_close_time > self.close_cooldown:
                    logger.info("X Gesture Detected -> Alt+F4")
                    pyautogui.hotkey('alt', 'f4')
                    message = "App Closed"
                    color = (0, 0, 255)
                    self.last_close_time = current_time
                    self.current_gesture_buffer = [] # Reset
                return img, message, color

            # ----------------------------------------------------
            # 2. SEPARATE ZONES LOGIC
            # ----------------------------------------------------
            # Define Volume Zone (Right side of screen, e.g., last 30% width)
            # Coordinates are based on the flipped image (0,0 is top-left)
            vol_zone_x_start = int(w * 0.7)
            vol_zone_x_end = w
            vol_zone_y_start = 0
            vol_zone_y_end = h
            
            # Draw Volume Zone (Visual Feedback)
            cv2.rectangle(img, (vol_zone_x_start, vol_zone_y_start), (vol_zone_x_end, vol_zone_y_end), (50, 50, 50), 2)
            cv2.putText(img, "Volume Zone", (vol_zone_x_start + 10, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (50, 50, 50), 2)
            
            # Use the first detected hand
            hand_lms = results.multi_hand_landmarks[0]
            
            # Check if hand is in Volume Zone (using Wrist as anchor)
            wrist_x = hand_lms.landmark[0].x * w
            wrist_y = hand_lms.landmark[0].y * h
            
            in_volume_zone = (vol_zone_x_start < wrist_x < vol_zone_x_end) and (vol_zone_y_start < wrist_y < vol_zone_y_end)
            
            # Highlight Zone if Active
            if in_volume_zone:
                 cv2.rectangle(img, (vol_zone_x_start, vol_zone_y_start), (vol_zone_x_end, vol_zone_y_end), (0, 255, 0), 2)
                 cv2.putText(img, "Volume Active", (vol_zone_x_start + 10, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
            
            fingers = self.get_finger_status(hand_lms)
            
            # Detect Instantaneous Gesture
            inst_gesture = self.detect_gesture_mode(fingers)
            
            # Update Buffer for Stability
            self.current_gesture_buffer.append(inst_gesture)
            if len(self.current_gesture_buffer) > self.BUFFER_SIZE:
                self.current_gesture_buffer.pop(0)
            
            from collections import Counter
            most_common = Counter(self.current_gesture_buffer).most_common(1)
            stable_gesture = most_common[0][0] if most_common else "UNKNOWN"
            
            # ----------------------------------------------------
            # 3. EXECUTE ACTIONS BASED ON ZONE
            # ----------------------------------------------------
            
            # --- VOLUME CONTROL (ONLY IN ZONE) ---
            if in_volume_zone:
                # We relax the strict finger requirement slightly inside the zone if needed, 
                # but "VOLUME_MODE" (Index Up, Others Down) is still good practice.
                # Let's trust the stable_gesture determination.
                
                if stable_gesture == "VOLUME_MODE":
                    message = "Volume Control"
                    color = (255, 165, 0) # Orange
                    
                    x1, y1 = hand_lms.landmark[4].x * w, hand_lms.landmark[4].y * h
                    x2, y2 = hand_lms.landmark[8].x * w, hand_lms.landmark[8].y * h
                    
                    # Calculate wrist velocity to lock volume during rapid movement (e.g. pulling hand away)
                    wrist = hand_lms.landmark[0]
                    wx, wy = wrist.x * w, wrist.y * h
                    
                    velocity = 0
                    if hasattr(self, 'prev_wrist') and self.prev_wrist:
                        prev_x, prev_y = self.prev_wrist
                        velocity = math.hypot(wx - prev_x, wy - prev_y)
                    self.prev_wrist = (wx, wy)
                    
                    # Visuals
                    cx, cy = (x1 + x2) // 2, (y1 + y2) // 2
                    
                    # Motion Lock Threshold
                    MOTION_THRESHOLD = 30.0 
                    
                    if velocity > MOTION_THRESHOLD:
                        # Locked State
                        cv2.putText(img, "LOCKED", (int(wx), int(wy) - 20), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 255), 2)
                        color = (0, 0, 255) 
                    else:
                        # Active State
                        cv2.line(img, (int(x1), int(y1)), (int(x2), int(y2)), (255, 0, 255), 3)
                        cv2.circle(img, (int(cx), int(cy)), 10, (255, 0, 255), cv2.FILLED)
                        
                        length = math.hypot(x2 - x1, y2 - y1)
                        
                        # Map length to volume
                        range_min = 15
                        range_max = 120
                        
                        if self.volume:
                            target_vol = np.interp(length, [range_min, range_max], [self.min_vol, self.max_vol])
                            target_per = np.interp(length, [range_min, range_max], [0, 100])
                            
                            # Apply Smoothing
                            if not hasattr(self, 'smooth_vol'): self.smooth_vol = target_vol
                            self.smooth_vol = 0.6 * target_vol + 0.4 * self.smooth_vol
                            
                            self.volume.SetMasterVolumeLevel(self.smooth_vol, None)
                            self.volume_per = target_per 
                            
                            # Clamp UI
                            if length <= range_min: self.volume_per = 0
                            elif length >= range_max: self.volume_per = 100
                            
                            # Update bar height
                            self.volume_bar = np.interp(length, [range_min, range_max], [400, 150])
                    
                    # Reset Video Trigger
                    self.last_gesture = "VOLUME_MODE" 

            # --- PLAY / PAUSE (ONLY OUTSIDE ZONE) ---
            else:
                if stable_gesture == "OPEN":
                    if self.last_gesture != "OPEN":
                         if self.last_gesture == "CLOSED" and (current_time - self.last_trigger_time > self.gesture_cooldown):
                            logger.info("Open Palm -> Resume")
                            pyautogui.press('space')
                            self.last_trigger_time = current_time
                            message = "Resuming"
                            color = (0, 255, 0)
                         self.last_gesture = "OPEN"
                
                elif stable_gesture == "CLOSED":
                    if self.last_gesture != "CLOSED":
                        if self.last_gesture == "OPEN" and (current_time - self.last_trigger_time > self.gesture_cooldown):
                            logger.info("Closed Fist -> Pause")
                            pyautogui.press('space')
                            self.last_trigger_time = current_time
                            message = "Pausing"
                            color = (0, 0, 255)
                        self.last_gesture = "CLOSED"
        
        # Always draw volume bar for feedback
        cv2.rectangle(img, (50, 150), (85, 400), (0, 255, 0), 3)
        cv2.rectangle(img, (50, int(self.volume_bar)), (85, 400), (0, 255, 0), cv2.FILLED)
        cv2.putText(img, f'{int(self.volume_per)} %', (40, 450), cv2.FONT_HERSHEY_COMPLEX, 1, (0, 255, 0), 3)
        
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
        logger.info("4. Pinch (Index+Thumb)-> Volume Control")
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
