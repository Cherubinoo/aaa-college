"""
Advanced MediaPipe Cheating Detection System
Real-time cheating detection using facial landmarks, pose estimation, and behavioral analysis
"""

import cv2
import numpy as np
import logging
from typing import Dict, List, Tuple, Optional
from datetime import datetime
import json

logger = logging.getLogger(__name__)

try:
    import mediapipe as mp
    MEDIAPIPE_AVAILABLE = True
except ImportError:
    MEDIAPIPE_AVAILABLE = False
    logger.warning("MediaPipe not available for cheating detection")

class MediaPipeCheatingDetector:
    """Advanced cheating detection using MediaPipe Face Mesh and Pose"""
    
    def __init__(self):
        if not MEDIAPIPE_AVAILABLE:
            raise ImportError("MediaPipe is required for cheating detection")
        
        # Initialize MediaPipe solutions
        self.mp_face_mesh = mp.solutions.face_mesh
        self.mp_pose = mp.solutions.pose
        self.mp_hands = mp.solutions.hands
        self.mp_drawing = mp.solutions.drawing_utils
        
        # Initialize detectors
        self.face_mesh = self.mp_face_mesh.FaceMesh(
            max_num_faces=3,  # Detect up to 3 faces (suspicious if >1)
            refine_landmarks=True,
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5
        )
        
        self.pose = self.mp_pose.Pose(
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5
        )
        
        self.hands = self.mp_hands.Hands(
            max_num_hands=2,
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5
        )
        
        # Cheating thresholds
        self.HEAD_TURN_THRESHOLD = 25  # degrees
        self.VERTICAL_TILT_THRESHOLD = 20  # degrees
        self.NO_FACE_THRESHOLD = 3  # seconds
        self.MULTIPLE_FACE_THRESHOLD = 2  # seconds
        self.LOOKING_AWAY_THRESHOLD = 5  # seconds
        self.PHONE_GESTURE_THRESHOLD = 3  # seconds
        
        # State tracking
        self.violations = []
        self.current_state = {
            'face_detected': False,
            'multiple_faces': 0,
            'head_pose': {'yaw': 0, 'pitch': 0, 'roll': 0},
            'looking_away': False,
            'hands_near_face': False,
            'suspicious_movement': False,
            'no_face_duration': 0,
            'looking_away_duration': 0,
            'multiple_face_duration': 0,
            'phone_gesture_duration': 0
        }
        
        self.last_detection_time = datetime.now()
        self.violation_counts = {
            'no_face': 0,
            'multiple_faces': 0,
            'looking_away': 0,
            'head_turned': 0,
            'suspicious_hand_movement': 0,
            'phone_usage': 0,
            'tab_switch': 0
        }
        
        # Reference landmarks for calibration
        self.baseline_pose = None
        self.frames_processed = 0
    
    def calculate_head_pose(self, face_landmarks, image_shape) -> Dict[str, float]:
        """Calculate head pose (yaw, pitch, roll) from facial landmarks"""
        h, w = image_shape[:2]
        
        # Key facial landmarks for pose estimation
        # Nose tip
        nose_tip = face_landmarks.landmark[1]
        # Chin
        chin = face_landmarks.landmark[152]
        # Left eye corner
        left_eye = face_landmarks.landmark[33]
        # Right eye corner
        right_eye = face_landmarks.landmark[263]
        # Left mouth corner
        left_mouth = face_landmarks.landmark[61]
        # Right mouth corner
        right_mouth = face_landmarks.landmark[291]
        
        # Convert to pixel coordinates
        nose_2d = (int(nose_tip.x * w), int(nose_tip.y * h))
        chin_2d = (int(chin.x * w), int(chin.y * h))
        left_eye_2d = (int(left_eye.x * w), int(left_eye.y * h))
        right_eye_2d = (int(right_eye.x * w), int(right_eye.y * h))
        
        # Calculate yaw (horizontal rotation)
        eye_center_x = (left_eye_2d[0] + right_eye_2d[0]) / 2
        face_center_x = w / 2
        yaw = (eye_center_x - face_center_x) / w * 60  # Normalize to ~±30 degrees
        
        # Calculate pitch (vertical tilt)
        nose_chin_distance = abs(nose_2d[1] - chin_2d[1])
        expected_distance = h * 0.15  # Expected distance when looking forward
        pitch = (nose_chin_distance - expected_distance) / expected_distance * 40
        
        # Calculate roll (head tilt)
        eye_angle = np.arctan2(
            right_eye_2d[1] - left_eye_2d[1],
            right_eye_2d[0] - left_eye_2d[0]
        )
        roll = np.degrees(eye_angle)
        
        return {
            'yaw': float(yaw),
            'pitch': float(pitch),
            'roll': float(roll)
        }
    
    def detect_phone_gesture(self, hand_landmarks, face_landmarks, image_shape) -> bool:
        """Detect if hand is in phone-holding position near ear"""
        if not hand_landmarks or not face_landmarks:
            return False
        
        h, w = image_shape[:2]
        
        # Get ear position from face landmarks
        left_ear = face_landmarks.landmark[234]
        right_ear = face_landmarks.landmark[454]
        
        # Get hand position (wrist and fingertips)
        wrist = hand_landmarks.landmark[0]
        index_tip = hand_landmarks.landmark[8]
        
        # Convert to pixel coordinates
        wrist_pos = np.array([wrist.x * w, wrist.y * h])
        index_pos = np.array([index_tip.x * w, index_tip.y * h])
        left_ear_pos = np.array([left_ear.x * w, left_ear.y * h])
        right_ear_pos = np.array([right_ear.x * w, right_ear.y * h])
        
        # Check if hand is near either ear
        dist_to_left_ear = np.linalg.norm(wrist_pos - left_ear_pos)
        dist_to_right_ear = np.linalg.norm(wrist_pos - right_ear_pos)
        
        # Phone gesture: hand near ear, fingers extended
        near_ear = min(dist_to_left_ear, dist_to_right_ear) < 100  # pixels
        
        return near_ear
    
    def analyze_frame(self, frame: np.ndarray) -> Dict:
        """Analyze a single frame for cheating behaviors"""
        self.frames_processed += 1
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        h, w = frame.shape[:2]
        
        # Process with MediaPipe
        face_results = self.face_mesh.process(rgb_frame)
        pose_results = self.pose.process(rgb_frame)
        hand_results = self.hands.process(rgb_frame)
        
        current_time = datetime.now()
        time_delta = (current_time - self.last_detection_time).total_seconds()
        self.last_detection_time = current_time
        
        analysis = {
            'timestamp': current_time.isoformat(),
            'violations': [],
            'warnings': [],
            'severity': 'normal',
            'face_count': 0,
            'head_pose': None,
            'looking_away': False,
            'suspicious_activity': False
        }
        
        # 1. FACE DETECTION
        if face_results.multi_face_landmarks:
            num_faces = len(face_results.multi_face_landmarks)
            analysis['face_count'] = num_faces
            self.current_state['face_detected'] = True
            self.current_state['no_face_duration'] = 0
            
            # Multiple faces detected (someone helping?)
            if num_faces > 1:
                self.current_state['multiple_face_duration'] += time_delta
                if self.current_state['multiple_face_duration'] >= self.MULTIPLE_FACE_THRESHOLD:
                    violation = {
                        'type': 'multiple_faces',
                        'severity': 'high',
                        'description': f'{num_faces} faces detected - possible external help',
                        'timestamp': current_time.isoformat(),
                        'confidence': 0.95
                    }
                    analysis['violations'].append(violation)
                    self.violations.append(violation)
                    self.violation_counts['multiple_faces'] += 1
                    analysis['severity'] = 'high'
            else:
                self.current_state['multiple_face_duration'] = 0
            
            # Analyze primary face (first detected)
            primary_face = face_results.multi_face_landmarks[0]
            
            # 2. HEAD POSE ANALYSIS
            head_pose = self.calculate_head_pose(primary_face, frame.shape)
            analysis['head_pose'] = head_pose
            self.current_state['head_pose'] = head_pose
            
            # Detect looking away (extreme head rotation)
            looking_away = (
                abs(head_pose['yaw']) > self.HEAD_TURN_THRESHOLD or
                abs(head_pose['pitch']) > self.VERTICAL_TILT_THRESHOLD
            )
            
            if looking_away:
                self.current_state['looking_away_duration'] += time_delta
                if self.current_state['looking_away_duration'] >= self.LOOKING_AWAY_THRESHOLD:
                    violation = {
                        'type': 'looking_away',
                        'severity': 'medium',
                        'description': f'Head turned away (yaw: {head_pose["yaw"]:.1f}°, pitch: {head_pose["pitch"]:.1f}°)',
                        'timestamp': current_time.isoformat(),
                        'confidence': 0.85,
                        'details': head_pose
                    }
                    analysis['violations'].append(violation)
                    self.violations.append(violation)
                    self.violation_counts['looking_away'] += 1
                    analysis['severity'] = 'medium'
                    analysis['looking_away'] = True
            else:
                self.current_state['looking_away_duration'] = 0
            
            # 3. HAND DETECTION (phone usage, covering face)
            if hand_results.multi_hand_landmarks:
                for hand_landmarks in hand_results.multi_hand_landmarks:
                    # Check for phone gesture
                    is_phone_gesture = self.detect_phone_gesture(
                        hand_landmarks, primary_face, frame.shape
                    )
                    
                    if is_phone_gesture:
                        self.current_state['phone_gesture_duration'] += time_delta
                        if self.current_state['phone_gesture_duration'] >= self.PHONE_GESTURE_THRESHOLD:
                            violation = {
                                'type': 'phone_usage',
                                'severity': 'high',
                                'description': 'Hand near ear - possible phone usage',
                                'timestamp': current_time.isoformat(),
                                'confidence': 0.80
                            }
                            analysis['violations'].append(violation)
                            self.violations.append(violation)
                            self.violation_counts['phone_usage'] += 1
                            analysis['severity'] = 'high'
                            analysis['suspicious_activity'] = True
                    else:
                        self.current_state['phone_gesture_duration'] = 0
        
        else:
            # No face detected
            self.current_state['face_detected'] = False
            self.current_state['no_face_duration'] += time_delta
            
            if self.current_state['no_face_duration'] >= self.NO_FACE_THRESHOLD:
                violation = {
                    'type': 'no_face',
                    'severity': 'high',
                    'description': f'No face detected for {self.current_state["no_face_duration"]:.1f}s',
                    'timestamp': current_time.isoformat(),
                    'confidence': 1.0
                }
                analysis['violations'].append(violation)
                self.violations.append(violation)
                self.violation_counts['no_face'] += 1
                analysis['severity'] = 'high'
        
        return analysis
    
    def get_violation_summary(self) -> Dict:
        """Get summary of all violations detected"""
        return {
            'total_violations': len(self.violations),
            'violation_counts': self.violation_counts,
            'recent_violations': self.violations[-10:],  # Last 10
            'risk_level': self._calculate_risk_level(),
            'frames_processed': self.frames_processed
        }
    
    def _calculate_risk_level(self) -> str:
        """Calculate overall risk level based on violations"""
        total_violations = len(self.violations)
        high_severity = sum(1 for v in self.violations if v.get('severity') == 'high')
        
        if high_severity >= 5 or total_violations >= 15:
            return 'critical'
        elif high_severity >= 3 or total_violations >= 10:
            return 'high'
        elif total_violations >= 5:
            return 'medium'
        else:
            return 'low'
    
    def draw_annotations(self, frame: np.ndarray, analysis: Dict) -> np.ndarray:
        """Draw visual annotations on frame for debugging/display"""
        annotated_frame = frame.copy()
        h, w = annotated_frame.shape[:2]
        
        # Draw status box
        status_color = (0, 255, 0)  # Green by default
        if analysis['severity'] == 'high':
            status_color = (0, 0, 255)  # Red
        elif analysis['severity'] == 'medium':
            status_color = (0, 165, 255)  # Orange
        
        # Draw header
        cv2.rectangle(annotated_frame, (10, 10), (w - 10, 80), (0, 0, 0), -1)
        cv2.rectangle(annotated_frame, (10, 10), (w - 10, 80), status_color, 2)
        
        # Status text
        status_text = f"Faces: {analysis['face_count']} | Violations: {len(self.violations)}"
        cv2.putText(annotated_frame, status_text, (20, 35),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
        
        # Head pose
        if analysis['head_pose']:
            pose = analysis['head_pose']
            pose_text = f"Yaw: {pose['yaw']:.1f}° | Pitch: {pose['pitch']:.1f}°"
            cv2.putText(annotated_frame, pose_text, (20, 60),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        
        # Display recent violations
        y_offset = 100
        for i, violation in enumerate(analysis['violations'][-3:]):  # Last 3
            violation_text = f"⚠ {violation['type'].upper()}: {violation['description'][:40]}"
            cv2.putText(annotated_frame, violation_text, (20, y_offset),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 255), 1)
            y_offset += 25
        
        return annotated_frame
    
    def reset(self):
        """Reset detector state"""
        self.violations = []
        self.current_state = {
            'face_detected': False,
            'multiple_faces': 0,
            'head_pose': {'yaw': 0, 'pitch': 0, 'roll': 0},
            'looking_away': False,
            'hands_near_face': False,
            'suspicious_movement': False,
            'no_face_duration': 0,
            'looking_away_duration': 0,
            'multiple_face_duration': 0,
            'phone_gesture_duration': 0
        }
        self.violation_counts = {
            'no_face': 0,
            'multiple_faces': 0,
            'looking_away': 0,
            'head_turned': 0,
            'suspicious_hand_movement': 0,
            'phone_usage': 0,
            'tab_switch': 0
        }
        self.frames_processed = 0
    
    def export_report(self) -> str:
        """Export detailed violation report as JSON"""
        report = {
            'summary': self.get_violation_summary(),
            'all_violations': self.violations,
            'final_state': self.current_state,
            'generated_at': datetime.now().isoformat()
        }
        return json.dumps(report, indent=2)

# Global detector instance
cheating_detector = None

def initialize_detector():
    """Initialize the global cheating detector"""
    global cheating_detector
    try:
        cheating_detector = MediaPipeCheatingDetector()
        logger.info("✅ MediaPipe Cheating Detector initialized")
        return True
    except Exception as e:
        logger.error(f"❌ Failed to initialize cheating detector: {e}")
        return False

def get_detector():
    """Get the global detector instance"""
    global cheating_detector
    if cheating_detector is None:
        initialize_detector()
    return cheating_detector
