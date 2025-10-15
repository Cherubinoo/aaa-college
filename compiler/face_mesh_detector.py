#!/usr/bin/env python3
"""
Google MediaPipe Face Mesh Detection for Suspicious Head Movement
Detects extreme left/right head turns and triggers suspicious activity capture
"""

import cv2
import numpy as np
import threading
import time
import os
import logging
from datetime import datetime
from typing import Dict, List, Tuple, Optional, Callable
from pathlib import Path
from collections import deque
import json

# Try to import MediaPipe with fallback
try:
    import mediapipe as mp
    MEDIAPIPE_AVAILABLE = True
    logger = logging.getLogger(__name__)
    logger.info("MediaPipe imported successfully for Face Mesh detection")
except ImportError as e:
    MEDIAPIPE_AVAILABLE = False
    logger = logging.getLogger(__name__)
    logger.error(f"MediaPipe not available: {e}")
    logger.error("Face Mesh detection will be disabled")
    mp = None

# Configure logging
logger = logging.getLogger(__name__)

class FaceMeshDetector:
    """Google MediaPipe Face Mesh detector for suspicious head movements"""
    
    def __init__(self):
        # Check if MediaPipe is available
        self.mediapipe_available = MEDIAPIPE_AVAILABLE
        
        if self.mediapipe_available:
            # Initialize MediaPipe Face Mesh
            self.mp_face_mesh = mp.solutions.face_mesh
            self.mp_drawing = mp.solutions.drawing_utils
            self.mp_drawing_styles = mp.solutions.drawing_styles
            
            # Face mesh configuration
            self.face_mesh = self.mp_face_mesh.FaceMesh(
                max_num_faces=1,
                refine_landmarks=True,
                min_detection_confidence=0.5,
                min_tracking_confidence=0.5
            )
            logger.info("Face Mesh initialized successfully")
        else:
            self.mp_face_mesh = None
            self.mp_drawing = None
            self.mp_drawing_styles = None
            self.face_mesh = None
            logger.warning("Face Mesh disabled - MediaPipe not available")
        
        # Head pose detection parameters
        self.head_turn_threshold = 25  # degrees - extreme left/right threshold
        self.detection_cooldown = 3    # seconds between detections
        self.last_detection_time = 0
        
        # Tracking state
        self.is_analyzing = False
        self.analysis_thread = None
        self.camera = None
        self.frame_queue = deque(maxlen=30)  # Keep last 30 frames
        
        # Detection results
        self.detection_results = deque(maxlen=1000)
        self.suspicious_events = deque(maxlen=100)
        
        # Callbacks for suspicious activity
        self.callbacks = []
        
        # Output directories
        base_path = Path(__file__).parent
        self.suspicious_video_dir = str(base_path / 'suspicious_video')
        self.suspicious_audio_dir = str(base_path / 'suspicious_audio')
        self.logs_dir = str(base_path / 'monitoring_logs')
        os.makedirs(self.suspicious_video_dir, exist_ok=True)
        os.makedirs(self.suspicious_audio_dir, exist_ok=True)
        os.makedirs(self.logs_dir, exist_ok=True)
        
        # Session logging
        self.session_id = None
        self.session_log_file = None
        self.all_detections = []
        
        logger.info("Face Mesh Detector initialized")
    
    def add_callback(self, callback: Callable):
        """Add callback for suspicious activity detection"""
        self.callbacks.append(callback)
    
    def start_analysis(self, camera_index: int = 0, session_id: str = None) -> bool:
        """Start face mesh analysis"""
        if not self.mediapipe_available:
            logger.error("Cannot start Face Mesh analysis - MediaPipe not available")
            return False
            
        if self.is_analyzing:
            logger.warning("Face mesh analysis already running")
            return True
        
        try:
            # Set session ID and create log file
            self.session_id = session_id or f"session_{int(time.time())}"
            self.session_log_file = os.path.join(self.logs_dir, f"face_detection_{self.session_id}.json")
            self.all_detections = []
            
            logger.info(f"📹 Starting MediaPipe Face Detection for session: {self.session_id}")
            logger.info(f"📝 Log file: {self.session_log_file}")
            
            # Initialize camera
            self.camera = cv2.VideoCapture(camera_index)
            if not self.camera.isOpened():
                logger.error(f"Could not open camera {camera_index}")
                return False
            
            # Set camera properties
            self.camera.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
            self.camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
            self.camera.set(cv2.CAP_PROP_FPS, 15)
            
            self.is_analyzing = True
            
            # Start analysis thread
            self.analysis_thread = threading.Thread(target=self._analysis_loop, daemon=True)
            self.analysis_thread.start()
            
            logger.info("Face mesh analysis started")
            return True
            
        except Exception as e:
            logger.error(f"Failed to start face mesh analysis: {e}")
            return False
    
    def stop_analysis(self):
        """Stop face mesh analysis and save complete log"""
        self.is_analyzing = False
        
        if self.analysis_thread:
            self.analysis_thread.join(timeout=2)
        
        if self.camera:
            self.camera.release()
            self.camera = None
        
        # Save complete session log
        if self.session_log_file and self.all_detections:
            try:
                import json
                log_data = {
                    'session_id': self.session_id,
                    'start_time': self.all_detections[0]['timestamp'] if self.all_detections else None,
                    'end_time': time.time(),
                    'total_detections': len(self.all_detections),
                    'suspicious_events': len(self.suspicious_events),
                    'suspicious_events_list': list(self.suspicious_events),
                    'all_detections': self.all_detections[:500],  # Limit to last 500
                    'summary': {
                        'total_frames_analyzed': len(self.all_detections),
                        'suspicious_count': len(self.suspicious_events),
                        'max_yaw': max((d.get('yaw', 0) for d in self.all_detections), default=0),
                        'min_yaw': min((d.get('yaw', 0) for d in self.all_detections), default=0),
                        'avg_yaw': sum((d.get('yaw', 0) for d in self.all_detections)) / len(self.all_detections) if self.all_detections else 0
                    }
                }
                
                with open(self.session_log_file, 'w') as f:
                    json.dump(log_data, f, indent=2, default=str)
                
                logger.info(f"✅ Saved complete face detection log: {self.session_log_file}")
                logger.info(f"📊 Total detections: {len(self.all_detections)}, Suspicious: {len(self.suspicious_events)}")
            except Exception as e:
                logger.error(f"Error saving session log: {e}")
        
        logger.info("Face mesh analysis stopped")
    
    def _analysis_loop(self):
        """Main analysis loop"""
        logger.info("Face mesh analysis loop started")
        
        while self.is_analyzing and self.camera:
            ret, frame = self.camera.read()
            if not ret:
                logger.warning("Failed to read frame from camera")
                continue
            
            try:
                # Add frame to queue
                self.frame_queue.append(frame.copy())
                
                # Analyze frame for head pose
                analysis_result = self._analyze_head_pose(frame)
                
                # Log ALL detections (not just suspicious ones)
                if analysis_result:
                    detection_log = {
                        'timestamp': time.time(),
                        'datetime': datetime.now().isoformat(),
                        'yaw': analysis_result.get('yaw', 0),
                        'pitch': analysis_result.get('pitch', 0),
                        'roll': analysis_result.get('roll', 0),
                        'face_detected': analysis_result.get('face_detected', False),
                        'is_suspicious': False
                    }
                    self.all_detections.append(detection_log)
                
                if analysis_result:
                    self.detection_results.append(analysis_result)
                    
                    # Check for suspicious head movement
                    if self._is_suspicious_head_movement(analysis_result):
                        self._handle_suspicious_detection(analysis_result, frame)
                
            except Exception as e:
                logger.error(f"Error in face mesh analysis: {e}")
            
            # Control frame rate
            time.sleep(1/15)  # 15 FPS
        
        logger.info("Face mesh analysis loop stopped")
    
    def _analyze_head_pose(self, frame) -> Optional[Dict]:
        """Analyze head pose using MediaPipe Face Mesh"""
        try:
            # Convert BGR to RGB
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            
            # Process frame
            results = self.face_mesh.process(rgb_frame)
            
            if not results.multi_face_landmarks:
                return None
            
            # Get first face landmarks
            face_landmarks = results.multi_face_landmarks[0]
            
            # Calculate head pose
            head_pose = self._calculate_head_pose(face_landmarks, frame.shape)
            
            return {
                'timestamp': time.time(),
                'face_detected': True,
                'head_pose': head_pose,
                'yaw': head_pose['yaw'],
                'pitch': head_pose['pitch'],
                'roll': head_pose['roll'],
                'landmarks_count': len(face_landmarks.landmark)
            }
            
        except Exception as e:
            logger.error(f"Error analyzing head pose: {e}")
            return None
    
    def _calculate_head_pose(self, landmarks, image_shape) -> Dict:
        """Calculate head pose angles from face landmarks"""
        try:
            height, width = image_shape[:2]
            
            # Key facial landmarks for head pose estimation
            # Nose tip
            nose_tip = landmarks.landmark[1]
            nose_x = int(nose_tip.x * width)
            nose_y = int(nose_tip.y * height)
            
            # Left and right eye corners
            left_eye = landmarks.landmark[33]  # Left eye outer corner
            right_eye = landmarks.landmark[263]  # Right eye outer corner
            
            left_eye_x = int(left_eye.x * width)
            right_eye_x = int(right_eye.x * width)
            
            # Calculate face center
            face_center_x = (left_eye_x + right_eye_x) / 2
            
            # Calculate yaw (left/right rotation)
            # Positive yaw = head turned right, Negative yaw = head turned left
            eye_distance = abs(right_eye_x - left_eye_x)
            nose_offset = nose_x - face_center_x
            
            if eye_distance > 0:
                yaw_ratio = nose_offset / (eye_distance / 2)
                yaw = np.arctan(yaw_ratio) * 180 / np.pi
            else:
                yaw = 0
            
            # Calculate pitch (up/down rotation) - simplified
            # Using nose position relative to eyes
            eye_y = (landmarks.landmark[33].y + landmarks.landmark[263].y) / 2 * height
            pitch_offset = nose_y - eye_y
            pitch = np.arctan(pitch_offset / 50) * 180 / np.pi  # Simplified calculation
            
            # Calculate roll (tilt) - using eye line angle
            eye_angle = np.arctan2(
                (landmarks.landmark[263].y - landmarks.landmark[33].y) * height,
                (landmarks.landmark[263].x - landmarks.landmark[33].x) * width
            )
            roll = eye_angle * 180 / np.pi
            
            return {
                'yaw': float(yaw),
                'pitch': float(pitch),
                'roll': float(roll),
                'nose_position': (nose_x, nose_y),
                'face_center': (face_center_x, eye_y),
                'eye_distance': eye_distance
            }
            
        except Exception as e:
            logger.error(f"Error calculating head pose: {e}")
            return {'yaw': 0, 'pitch': 0, 'roll': 0}
    
    def _is_suspicious_head_movement(self, analysis_result: Dict) -> bool:
        """Check if head movement is suspicious (extreme left/right turn)"""
        try:
            yaw = analysis_result.get('yaw', 0)
            
            # Check cooldown
            current_time = time.time()
            if current_time - self.last_detection_time < self.detection_cooldown:
                return False
            
            # Check for extreme head turns
            if abs(yaw) > self.head_turn_threshold:
                direction = "RIGHT" if yaw > 0 else "LEFT"
                logger.warning(f"🚨 EXTREME HEAD TURN DETECTED: {direction} ({yaw:.1f}°)")
                return True
            
            return False
            
        except Exception as e:
            logger.error(f"Error checking suspicious movement: {e}")
            return False
    
    def _handle_suspicious_detection(self, analysis_result: Dict, frame):
        """Handle suspicious head movement detection"""
        try:
            current_time = time.time()
            self.last_detection_time = current_time
            
            yaw = analysis_result.get('yaw', 0)
            direction = "RIGHT" if yaw > 0 else "LEFT"
            
            # Create event data
            event_data = {
                'event_id': f"head_turn_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')[:-3]}",
                'timestamp': current_time,
                'detection_type': 'extreme_head_turn',
                'direction': direction,
                'yaw_angle': yaw,
                'analysis_result': analysis_result,
                'reason': f"🔄 EXTREME HEAD TURN {direction} ({yaw:.1f}°) - CAPTURING 10-SEC CLIP"
            }
            
            # Add to suspicious events
            self.suspicious_events.append(event_data)
            
            # Log the event
            self._log_suspicious_event(event_data)
            
            # Trigger capture
            self._trigger_suspicious_capture(event_data)
            
            # Call callbacks
            for callback in self.callbacks:
                try:
                    callback(event_data)
                except Exception as e:
                    logger.error(f"Error in callback: {e}")
            
            logger.warning(f"🎯 Suspicious head movement captured: {event_data['event_id']}")
            
        except Exception as e:
            logger.error(f"Error handling suspicious detection: {e}")
    
    def _trigger_suspicious_capture(self, event_data: Dict):
        """Trigger 10-second video+audio capture"""
        try:
            # Import here to avoid circular imports
            try:
                from advanced_audio_analyzer import advanced_audio_analyzer
                # Trigger the existing suspicious capture system
                if hasattr(advanced_audio_analyzer, '_trigger_video_recording'):
                    advanced_audio_analyzer._trigger_video_recording(
                        event_data['event_id'], 
                        event_data['timestamp']
                    )
                    logger.info("🎬 Triggered 10-second capture via advanced audio analyzer")
                else:
                    logger.warning("Advanced audio analyzer capture not available")
            except ImportError:
                logger.warning("Could not import advanced_audio_analyzer for capture")
            
        except Exception as e:
            logger.error(f"Error triggering suspicious capture: {e}")
    
    def _log_suspicious_event(self, event_data: Dict):
        """Log suspicious event to file"""
        try:
            base_path = Path(__file__).parent
            log_file = str(base_path / 'face_mesh_events.log')
            
            with open(log_file, 'a', encoding='utf-8') as f:
                log_entry = {
                    'timestamp': datetime.now().isoformat(),
                    'event': event_data
                }
                f.write(json.dumps(log_entry, default=self._json_serializer) + '\n')
                
        except Exception as e:
            logger.error(f"Error logging face mesh event: {e}")
    
    def _json_serializer(self, obj):
        """Custom JSON serializer for numpy types"""
        if isinstance(obj, np.integer):
            return int(obj)
        elif isinstance(obj, np.floating):
            return float(obj)
        elif isinstance(obj, np.ndarray):
            return obj.tolist()
        elif isinstance(obj, (np.bool_, bool)):
            return bool(obj)
        raise TypeError(f"Object of type {type(obj)} is not JSON serializable")
    
    def get_analysis_summary(self) -> Dict:
        """Get summary of face mesh analysis"""
        if not self.detection_results:
            return {'error': 'No analysis data available'}
        
        recent_results = list(self.detection_results)[-100:]  # Last 100 analyses
        
        # Calculate statistics
        yaw_angles = [r.get('yaw', 0) for r in recent_results]
        avg_yaw = np.mean(yaw_angles) if yaw_angles else 0
        max_yaw = max(yaw_angles) if yaw_angles else 0
        min_yaw = min(yaw_angles) if yaw_angles else 0
        
        return {
            'total_analyses': len(self.detection_results),
            'suspicious_events': len(self.suspicious_events),
            'average_yaw': float(avg_yaw),
            'max_yaw_right': float(max_yaw),
            'max_yaw_left': float(min_yaw),
            'head_turn_threshold': self.head_turn_threshold,
            'recent_suspicious_events': list(self.suspicious_events)[-5:],  # Last 5 events
            'analysis_active': self.is_analyzing
        }
    
    def cleanup(self):
        """Clean up resources"""
        try:
            self.stop_analysis()
            logger.info("Face mesh detector cleaned up")
        except Exception as e:
            logger.error(f"Error during cleanup: {e}")

# Global instance
face_mesh_detector = FaceMeshDetector()

def start_face_mesh_detection():
    """Start face mesh detection"""
    return face_mesh_detector.start_analysis()

def stop_face_mesh_detection():
    """Stop face mesh detection"""
    face_mesh_detector.stop_analysis()

def get_face_mesh_status():
    """Get face mesh detection status"""
    return face_mesh_detector.get_analysis_summary()

if __name__ == "__main__":
    # Test the face mesh detector
    print("Testing Face Mesh Detector...")
    
    detector = FaceMeshDetector()
    
    try:
        if detector.start_analysis():
            print("Face mesh detection started. Turn your head left/right to test.")
            print("Press Ctrl+C to stop...")
            
            # Run for 30 seconds or until interrupted
            time.sleep(30)
            
        else:
            print("Failed to start face mesh detection")
            
    except KeyboardInterrupt:
        print("\nStopping...")
    finally:
        detector.stop_analysis()
        detector.cleanup()
        
        # Print summary
        summary = detector.get_analysis_summary()
        print("\nAnalysis Summary:")
        print(json.dumps(summary, indent=2))
