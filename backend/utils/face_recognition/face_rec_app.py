import warnings
# Suppress the pkg_resources deprecation warning from face_recognition_models
warnings.filterwarnings("ignore", category=UserWarning, module='face_recognition_models')

import cv2
import face_recognition as fr
import pickle
import os
import numpy as np
import mediapipe as mp

# Constants
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.abspath(os.path.join(BASE_DIR, "../../data/faces"))
FACES_FILE_PATH = os.path.join(DATA_DIR, "faces_data.pkl")

class FaceRecApp:
    def __init__(self):
        self.known_face_encodings = []
        self.known_face_names = []
        self.load_data()
        
        # Initialize MediaPipe Face Detection
        self.mp_face_detection = mp.solutions.face_detection
        self.face_detection = self.mp_face_detection.FaceDetection(
            model_selection=1,  # 0 for short range, 1 for long range (5 meters+)
            min_detection_confidence=0.5
        )

    def load_data(self):
        """Loads face data from the pickle file."""
        if not os.path.exists(DATA_DIR):
            os.makedirs(DATA_DIR)
        
        if os.path.exists(FACES_FILE_PATH):
            try:
                with open(FACES_FILE_PATH, 'rb') as f:
                    data = pickle.load(f)
                    self.known_face_encodings = data.get("encodings", [])
                    self.known_face_names = data.get("names", [])
                    print(f"[INFO] Loaded {len(self.known_face_names)} face templates from storage.")
            except Exception as e:
                print(f"[ERROR] Could not load data: {e}. Starting fresh.")
                # If corrupted, start fresh but don't delete automatically unless explicitly asked
        else:
            print("[INFO] No existing data found. Starting fresh.")

    def save_data(self):
        """Saves current face data to the pickle file."""
        data = {
            "encodings": self.known_face_encodings,
            "names": self.known_face_names
        }
        try:
            with open(FACES_FILE_PATH, 'wb') as f:
                pickle.dump(data, f)
            print("[INFO] Data saved successfully.")
        except Exception as e:
            print(f"[ERROR] Could not save data: {e}")

    def get_face_locations_mediapipe(self, frame_rgb):
        """
        Uses MediaPipe to detect faces and returns them in the format 
        expected by face_recognition (top, right, bottom, left).
        """
        results = self.face_detection.process(frame_rgb)
        css_boxes = []
        
        if results.detections:
            h, w, _ = frame_rgb.shape
            for detection in results.detections:
                bboxC = detection.location_data.relative_bounding_box
                
                # Convert to pixel coordinates
                xmin = int(bboxC.xmin * w)
                ymin = int(bboxC.ymin * h)
                width = int(bboxC.width * w)
                height = int(bboxC.height * h)
                
                # Ensure within bounds
                xmin = max(0, xmin)
                ymin = max(0, ymin)
                width = min(w - xmin, width)
                height = min(h - ymin, height)
                
                # Convert to (top, right, bottom, left)
                top = ymin
                right = xmin + width
                bottom = ymin + height
                left = xmin
                
                # Expand the box slightly for better encoding context
                padding_h = int(height * 0.1)
                padding_w = int(width * 0.1)
                
                top = max(0, top - padding_h)
                bottom = min(h, bottom + padding_h)
                left = max(0, left - padding_w)
                right = min(w, right + padding_w)
                
                css_boxes.append((top, right, bottom, left))
                
        return css_boxes

    def add_face(self):
        """Captures a face from webcam with detailed multi-angle scanning."""
        name = input("Enter the name for this new face: ").strip()
        if not name:
            print("Name cannot be empty.")
            return

        print("\n[INFO] Starting detailed face scan.")
        print("We will capture 5 angles: Front, slightly Left, slightly Right, slightly Up, slightly Down.")
        print("Please follow the instructions on screen.")
        
        video_capture = cv2.VideoCapture(0)
        
        angles = [
            "FRONT VIEW (Look straight at camera)",
            "LEFT SIDE (Turn head slightly left)",
            "RIGHT SIDE (Turn head slightly right)",
            "UPWARD (Tilt head slightly up)",
            "DOWNWARD (Tilt head slightly down)"
        ]
        
        for angle_desc in angles:
            print(f"\nPrepare for: {angle_desc}")
            print("Press 'S' when ready to scan this angle, or 'Q' to abort.")
            
            while True:
                ret, frame = video_capture.read()
                if not ret:
                    print("Failed to grab frame.")
                    break

                # Convert to RGB
                frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                
                # Detect face for visualization
                boxes = self.get_face_locations_mediapipe(frame_rgb)
                
                display_frame = frame.copy()
                
                cv2.putText(display_frame, f"Pose: {angle_desc}", (10, 30), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 0), 2)
                cv2.putText(display_frame, "Press 'S' to scan, 'Q' to quit registration", (10, 60), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 1)

                if len(boxes) == 1:
                    top, right, bottom, left = boxes[0]
                    cv2.rectangle(display_frame, (left, top), (right, bottom), (0, 255, 0), 2)
                elif len(boxes) == 0:
                    cv2.putText(display_frame, "NO FACE DETECTED", (10, 100), 
                               cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
                else:
                    cv2.putText(display_frame, "MULTIPLE FACES DETECTED", (10, 100), 
                               cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)

                cv2.imshow('Registration', display_frame)

                key = cv2.waitKey(1) & 0xFF
                if key == ord('s'):
                    if len(boxes) != 1:
                        print("Please ensure exactly one face is visible.")
                        continue
                        
                    # Capture Encoding using alias fr
                    try:
                        encodings = fr.face_encodings(frame_rgb, boxes)
                        if encodings:
                            self.known_face_names.append(name)
                            self.known_face_encodings.append(encodings[0])
                            print(f"Captured: {angle_desc}")
                            # Flash effect
                            cv2.rectangle(display_frame, (0,0), (display_frame.shape[1], display_frame.shape[0]), (255,255,255), cv2.FILLED)
                            cv2.imshow('Registration', display_frame)
                            cv2.waitKey(100)
                            break
                        else:
                            print("Could not encode face. Please check lighting.")
                    except AttributeError:
                        print("Error: Library 'face_recognition' missing attribute 'face_encodings'. Check installation or filename conflicts.")
                        return

                elif key == ord('q'):
                    print("Registration cancelled.")
                    video_capture.release()
                    cv2.destroyAllWindows()
                    return

        self.save_data()
        print(f"\n[SUCCESS] detailed data saved for {name}!")
        video_capture.release()
        cv2.destroyAllWindows()

    def list_faces(self):
        """Lists all registered faces."""
        print("\n--- Registered Faces ---")
        unique_names = sorted(list(set(self.known_face_names)))
        if not unique_names:
            print("No faces registered.")
        else:
            for idx, name in enumerate(unique_names):
                count = self.known_face_names.count(name)
                print(f"{idx + 1}. {name} ({count} scans)")
        print("------------------------\n")

    def delete_face(self):
        """Deletes a registered face."""
        self.list_faces()
        unique_names = sorted(list(set(self.known_face_names)))
        
        if not unique_names:
            return

        name_to_delete = input("Enter the unique name to delete: ").strip()
        
        if name_to_delete in unique_names:
            # Remove all instances
            indices = [i for i, x in enumerate(self.known_face_names) if x == name_to_delete]
            for i in sorted(indices, reverse=True):
                self.known_face_names.pop(i)
                self.known_face_encodings.pop(i)
            print(f"Deleted all records for {name_to_delete}.")
            self.save_data()
        else:
            print("Name not found.")

    def run_recognition(self):
        """Main loop for live recognition utilizing MediaPipe for long-range detection."""
        print("[INFO] Starting High-Accuracy Recognition... Press 'q' to quit.")
        video_capture = cv2.VideoCapture(0)
        
        process_every_n_frames = 3
        frame_count = 0
        
        # Tracking: associate current boxes with last known names if skipping recognition
        last_detected_names = []
        last_boxes = []

        while True:
            ret, frame = video_capture.read()
            if not ret:
                print("Failed to start camera.")
                break

            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            
            # 1. Use MediaPipe for FAST detection (every frame)
            boxes = self.get_face_locations_mediapipe(frame_rgb)
            
            current_names = []
            
            # 2. Recognition Logic (Optimized)
            if frame_count % process_every_n_frames == 0:
                if self.known_face_encodings and boxes:
                    # Recognize on FULL RES image for accuracy
                    encodings = fr.face_encodings(frame_rgb, boxes)
                    
                    for face_encoding in encodings:
                        face_distances = fr.face_distance(self.known_face_encodings, face_encoding)
                        best_match_index = np.argmin(face_distances)
                        if face_distances[best_match_index] < 0.5: # Strict threshold
                            name = self.known_face_names[best_match_index]
                        else:
                            name = "Unknown"
                        current_names.append(name)
                else:
                    current_names = ["Unknown"] * len(boxes)
                
                last_detected_names = current_names
                last_boxes = boxes
            else:
                # Tracking / Simple Association
                # If we have previous boxes and names, try to match current boxes to them
                if last_boxes and last_detected_names:
                    for box in boxes:
                        # Find closest box in last_boxes
                        best_iou = 0
                        best_name = "Unknown"
                        
                        top1, right1, bottom1, left1 = box
                        area1 = (bottom1 - top1) * (right1 - left1)
                        
                        for (top2, right2, bottom2, left2), name in zip(last_boxes, last_detected_names):
                            # IoU Calculation
                            yA = max(top1, top2)
                            xA = max(left1, left2)
                            yB = min(bottom1, bottom2)
                            xB = min(right1, right2)
                            
                            interArea = max(0, xB - xA) * max(0, yB - yA)
                            area2 = (bottom2 - top2) * (right2 - left2)
                            if area1 + area2 - interArea > 0:
                                iou = interArea / float(area1 + area2 - interArea)
                                if iou > best_iou:
                                    best_iou = iou
                                    best_name = name
                        
                        if best_iou > 0.3: # Low threshold for frame-to-frame overlap
                            current_names.append(best_name)
                        else:
                            current_names.append("Unknown")
                else:
                     current_names = ["Unknown"] * len(boxes)

            # Draw results
            for (top, right, bottom, left), name in zip(boxes, current_names):
                color = (0, 255, 0) if name != "Unknown" else (0, 0, 255)
                
                # Fancy box
                cv2.rectangle(frame, (left, top), (right, bottom), color, 1)
                
                l = 30
                t = 5
                # Corners
                cv2.line(frame, (left, top), (left + l, top), color, t)
                cv2.line(frame, (left, top), (left, top + l), color, t)
                cv2.line(frame, (right, top), (right - l, top), color, t)
                cv2.line(frame, (right, top), (right, top + l), color, t)
                cv2.line(frame, (left, bottom), (left + l, bottom), color, t)
                cv2.line(frame, (left, bottom), (left, bottom - l), color, t)
                cv2.line(frame, (right, bottom), (right - l, bottom), color, t)
                cv2.line(frame, (right, bottom), (right, bottom - l), color, t)

                # Name Tag
                cv2.rectangle(frame, (left, bottom - 35), (right, bottom), color, cv2.FILLED)
                font = cv2.FONT_HERSHEY_DUPLEX
                cv2.putText(frame, name, (left + 6, bottom - 6), font, 1.0, (255, 255, 255), 1)

            cv2.imshow('Face Recognition System', frame)

            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
            
            frame_count += 1

        video_capture.release()
        cv2.destroyAllWindows()

def main():
    app = FaceRecApp()
    while True:
        print("\n=== Advanced Face Recognition System ===")
        print("1. Start Recognition (High Accuracy)")
        print("2. Add New Face (Multi-Angle Scan)")
        print("3. List Saved Faces")
        print("4. Delete Face")
        print("5. Exit")
        
        choice = input("Select option: ")
        
        if choice == '1':
            app.run_recognition()
        elif choice == '2':
            app.add_face()
        elif choice == '3':
            app.list_faces()
        elif choice == '4':
            app.delete_face()
        elif choice == '5':
            print("Exiting...")
            break
        else:
            print("Invalid choice, try again.")

if __name__ == "__main__":
    main()
