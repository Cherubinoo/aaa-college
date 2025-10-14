#!/usr/bin/env python3
"""
MediaPipe Video Analysis for Cheat Detection
Analyzes video for suspicious behavior patterns using MediaPipe
"""

import cv2
import numpy as np
import mediapipe as mp
import json
import logging
from datetime import datetime
from typing import Dict, List, Any, Optional, Tuple
import math

# Configure logging
logger = logging.getLogger(__name__)

class MediaPipeVideoAnalyzer:
    """Advanced video analysis using MediaPipe for cheat detection"""
    
    def __init__(self):
        # Initialize MediaPipe solutions
        self.mp_face_detection = mp.solutions.face_detection
        self.mp_face_mesh = mp.solutions.face_mesh
        self.mp_hands = mp.solutions.hands
        self.mp_pose = mp.solutions.pose
        self.mp_drawing = mp.solutions.drawing_utils
        
        # Initialize detectors
        self.face_detection = self.mp_face_detection.FaceDetection(
            model_selection=0, min_detection_confidence=0.5
        )
        self.face_mesh = self.mp_face_mesh.FaceMesh(
            max_num_faces=1,
            refine_landmarks=True,
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5
        )
        self.hands = self.mp_hands.Hands(
            static_image_mode=False,
            max_num_hands=2,
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5
        )
        self.pose = self.mp_pose.Pose(
            static_image_mode=False,
            model_complexity=1,
            smooth_landmarks=True,
            enable_segmentation=False,
            smooth_segmentation=True,
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5
        )
        
        # Analysis state
        self.analysis_data = []
        self.suspicious_events = []
        self.frame_count = 0
        
        # Thresholds for cheat detection
        self.thresholds = {
            'face_absence_frames': 30,  # Max frames without face
            'multiple_faces_threshold': 2,  # Max faces allowed
            'head_turn_angle': 45,  # Max head turn angle in degrees
            'hand_near_face_distance': 0.1,  # Distance threshold for hand near face
            'pose_deviation_threshold': 0.3,  # Body pose deviation threshold
            'eye_gaze_deviation': 30,  # Eye gaze deviation in degrees
        }
        
        # Tracking variables
        self.face_absent_count = 0
        self.last_head_position = None
        self.baseline_pose = None
        self.suspicious_behavior_count = 0
        
    def analyze_frame(self, frame: np.ndarray, timestamp: float = None) -> Dict[str, Any]:
        """Analyze a single frame for suspicious behavior"""
        if timestamp is None:
            timestamp = datetime.now().timestamp()
            
        self.frame_count += 1
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        
        analysis_result = {
            'timestamp': timestamp,
            'frame_number': self.frame_count,
            'face_analysis': {},
            'hand_analysis': {},
            'pose_analysis': {},
            'suspicious_events': [],
            'cheat_score': 0.0
        }
        
        # Face detection and analysis
        face_results = self.face_detection.process(rgb_frame)
        analysis_result['face_analysis'] = self._analyze_faces(face_results, frame.shape)
        
        # Face mesh for detailed analysis
        mesh_results = self.face_mesh.process(rgb_frame)
        if mesh_results.multi_face_landmarks:
            analysis_result['face_analysis'].update(
                self._analyze_face_mesh(mesh_results.multi_face_landmarks[0], frame.shape)
            )
        
        # Hand detection
        hand_results = self.hands.process(rgb_frame)
        analysis_result['hand_analysis'] = self._analyze_hands(hand_results, frame.shape)
        
        # Pose detection
        pose_results = self.pose.process(rgb_frame)
        analysis_result['pose_analysis'] = self._analyze_pose(pose_results, frame.shape)
        
        # Detect suspicious behavior
        suspicious_events = self._detect_suspicious_behavior(analysis_result)
        analysis_result['suspicious_events'] = suspicious_events
        analysis_result['cheat_score'] = self._calculate_cheat_score(analysis_result)
        
        # Store analysis data
        self.analysis_data.append(analysis_result)
        
        return analysis_result
    
    def _analyze_faces(self, results, frame_shape: Tuple[int, int, int]) -> Dict[str, Any]:
        """Analyze face detection results"""
        h, w, _ = frame_shape
        
        face_analysis = {
            'faces_detected': 0,
            'face_positions': [],
            'face_confidence': [],
            'multiple_faces': False,
            'no_face_detected': True
        }
        
        if results.detections:
            face_analysis['faces_detected'] = len(results.detections)
            face_analysis['no_face_detected'] = False
            
            for detection in results.detections:
                bbox = detection.location_data.relative_bounding_box
                confidence = detection.score[0]
                
                # Convert to pixel coordinates
                x = int(bbox.xmin * w)
                y = int(bbox.ymin * h)
                width = int(bbox.width * w)
                height = int(bbox.height * h)
                
                face_analysis['face_positions'].append({
                    'x': x, 'y': y, 'width': width, 'height': height,
                    'center_x': x + width // 2, 'center_y': y + height // 2
                })
                face_analysis['face_confidence'].append(confidence)
            
            # Check for multiple faces
            if len(results.detections) > 1:
                face_analysis['multiple_faces'] = True
                self.face_absent_count = 0
        else:
            self.face_absent_count += 1
            
        return face_analysis
    
    def _analyze_face_mesh(self, landmarks, frame_shape: Tuple[int, int, int]) -> Dict[str, Any]:
        """Analyze face mesh for head pose and eye gaze"""
        h, w, _ = frame_shape
        
        # Key landmark indices for head pose estimation
        nose_tip = landmarks.landmark[1]
        chin = landmarks.landmark[175]
        left_eye_corner = landmarks.landmark[33]
        right_eye_corner = landmarks.landmark[263]
        left_ear = landmarks.landmark[234]
        right_ear = landmarks.landmark[454]
        
        # Convert to pixel coordinates
        nose_tip_px = (int(nose_tip.x * w), int(nose_tip.y * h))
        chin_px = (int(chin.x * w), int(chin.y * h))
        left_eye_px = (int(left_eye_corner.x * w), int(left_eye_corner.y * h))
        right_eye_px = (int(right_eye_corner.x * w), int(right_eye_corner.y * h))
        
        # Calculate head pose angles
        head_pose = self._calculate_head_pose(
            nose_tip_px, chin_px, left_eye_px, right_eye_px
        )
        
        # Calculate eye gaze direction
        eye_gaze = self._calculate_eye_gaze(landmarks, w, h)
        
        return {
            'head_pose': head_pose,
            'eye_gaze': eye_gaze,
            'head_turned': abs(head_pose['yaw']) > self.thresholds['head_turn_angle'],
            'looking_away': abs(eye_gaze['horizontal']) > self.thresholds['eye_gaze_deviation']
        }
    
    def _analyze_hands(self, results, frame_shape: Tuple[int, int, int]) -> Dict[str, Any]:
        """Analyze hand detection results"""
        h, w, _ = frame_shape
        
        hand_analysis = {
            'hands_detected': 0,
            'hand_positions': [],
            'hands_near_face': False,
            'suspicious_hand_gestures': []
        }
        
        if results.multi_hand_landmarks:
            hand_analysis['hands_detected'] = len(results.multi_hand_landmarks)
            
            for hand_landmarks in results.multi_hand_landmarks:
                # Get hand center position
                hand_center = self._get_hand_center(hand_landmarks, w, h)
                hand_analysis['hand_positions'].append(hand_center)
                
                # Check if hand is near face area (suspicious behavior)
                if self._is_hand_near_face(hand_center, frame_shape):
                    hand_analysis['hands_near_face'] = True
                
                # Detect suspicious gestures
                gestures = self._detect_hand_gestures(hand_landmarks)
                hand_analysis['suspicious_hand_gestures'].extend(gestures)
        
        return hand_analysis
    
    def _analyze_pose(self, results, frame_shape: Tuple[int, int, int]) -> Dict[str, Any]:
        """Analyze body pose for suspicious behavior"""
        h, w, _ = frame_shape
        
        pose_analysis = {
            'pose_detected': False,
            'body_angle': 0,
            'leaning': False,
            'unusual_posture': False
        }
        
        if results.pose_landmarks:
            pose_analysis['pose_detected'] = True
            
            # Calculate body angle and posture
            shoulders = self._get_shoulder_landmarks(results.pose_landmarks, w, h)
            if shoulders:
                body_angle = self._calculate_body_angle(shoulders)
                pose_analysis['body_angle'] = body_angle
                pose_analysis['leaning'] = abs(body_angle) > 20  # Degrees
                
                # Check for unusual posture compared to baseline
                if self.baseline_pose is None:
                    self.baseline_pose = shoulders
                else:
                    deviation = self._calculate_pose_deviation(shoulders, self.baseline_pose)
                    pose_analysis['unusual_posture'] = deviation > self.thresholds['pose_deviation_threshold']
        
        return pose_analysis
    
    def _detect_suspicious_behavior(self, analysis: Dict[str, Any]) -> List[str]:
        """Detect suspicious behavior patterns"""
        suspicious_events = []
        
        # No face detected for too long
        if self.face_absent_count > self.thresholds['face_absence_frames']:
            suspicious_events.append('prolonged_face_absence')
        
        # Multiple faces detected
        if analysis['face_analysis'].get('multiple_faces', False):
            suspicious_events.append('multiple_faces_detected')
        
        # Head turned away significantly
        if analysis['face_analysis'].get('head_turned', False):
            suspicious_events.append('head_turned_away')
        
        # Looking away from screen
        if analysis['face_analysis'].get('looking_away', False):
            suspicious_events.append('looking_away_from_screen')
        
        # Hands near face (potential cheating gesture)
        if analysis['hand_analysis'].get('hands_near_face', False):
            suspicious_events.append('hands_near_face')
        
        # Unusual body posture
        if analysis['pose_analysis'].get('unusual_posture', False):
            suspicious_events.append('unusual_body_posture')
        
        # Leaning excessively
        if analysis['pose_analysis'].get('leaning', False):
            suspicious_events.append('excessive_leaning')
        
        # Store suspicious events
        for event in suspicious_events:
            self.suspicious_events.append({
                'event': event,
                'timestamp': analysis['timestamp'],
                'frame_number': analysis['frame_number']
            })
        
        return suspicious_events
    
    def _calculate_cheat_score(self, analysis: Dict[str, Any]) -> float:
        """Calculate a cheat probability score (0-1)"""
        score = 0.0
        
        # Weight different suspicious behaviors
        weights = {
            'multiple_faces_detected': 0.8,
            'prolonged_face_absence': 0.7,
            'head_turned_away': 0.4,
            'looking_away_from_screen': 0.3,
            'hands_near_face': 0.5,
            'unusual_body_posture': 0.3,
            'excessive_leaning': 0.2
        }
        
        for event in analysis['suspicious_events']:
            score += weights.get(event, 0.1)
        
        # Normalize score to 0-1 range
        return min(score, 1.0)
    
    def _calculate_head_pose(self, nose_tip, chin, left_eye, right_eye) -> Dict[str, float]:
        """Calculate head pose angles"""
        # Calculate yaw (left-right rotation)
        eye_center = ((left_eye[0] + right_eye[0]) // 2, (left_eye[1] + right_eye[1]) // 2)
        dx = nose_tip[0] - eye_center[0]
        dy = nose_tip[1] - eye_center[1]
        yaw = math.degrees(math.atan2(dx, dy))
        
        # Calculate pitch (up-down rotation)
        nose_chin_dy = chin[1] - nose_tip[1]
        nose_chin_dx = chin[0] - nose_tip[0]
        pitch = math.degrees(math.atan2(nose_chin_dy, nose_chin_dx)) - 90
        
        # Calculate roll (tilt)
        eye_dx = right_eye[0] - left_eye[0]
        eye_dy = right_eye[1] - left_eye[1]
        roll = math.degrees(math.atan2(eye_dy, eye_dx))
        
        return {'yaw': yaw, 'pitch': pitch, 'roll': roll}
    
    def _calculate_eye_gaze(self, landmarks, w: int, h: int) -> Dict[str, float]:
        """Calculate eye gaze direction"""
        # Simplified gaze estimation using eye landmarks
        left_eye_center = landmarks.landmark[159]  # Left eye center
        right_eye_center = landmarks.landmark[386]  # Right eye center
        
        # Calculate average gaze direction
        avg_x = (left_eye_center.x + right_eye_center.x) / 2
        avg_y = (left_eye_center.y + right_eye_center.y) / 2
        
        # Convert to angles (simplified)
        horizontal = (avg_x - 0.5) * 60  # Degrees from center
        vertical = (avg_y - 0.5) * 40    # Degrees from center
        
        return {'horizontal': horizontal, 'vertical': vertical}
    
    def _get_hand_center(self, hand_landmarks, w: int, h: int) -> Dict[str, int]:
        """Get center position of hand"""
        x_coords = [lm.x * w for lm in hand_landmarks.landmark]
        y_coords = [lm.y * h for lm in hand_landmarks.landmark]
        
        return {
            'x': int(sum(x_coords) / len(x_coords)),
            'y': int(sum(y_coords) / len(y_coords))
        }
    
    def _is_hand_near_face(self, hand_center: Dict[str, int], frame_shape: Tuple[int, int, int]) -> bool:
        """Check if hand is near face area"""
        h, w, _ = frame_shape
        
        # Define face area (upper portion of frame)
        face_area_top = int(h * 0.1)
        face_area_bottom = int(h * 0.6)
        face_area_left = int(w * 0.2)
        face_area_right = int(w * 0.8)
        
        return (face_area_left <= hand_center['x'] <= face_area_right and
                face_area_top <= hand_center['y'] <= face_area_bottom)
    
    def _detect_hand_gestures(self, hand_landmarks) -> List[str]:
        """Detect suspicious hand gestures"""
        gestures = []
        
        # Simple gesture detection based on finger positions
        # This is a simplified implementation
        thumb_tip = hand_landmarks.landmark[4]
        index_tip = hand_landmarks.landmark[8]
        middle_tip = hand_landmarks.landmark[12]
        
        # Check for pointing gesture (could indicate looking at notes)
        if index_tip.y < thumb_tip.y and middle_tip.y > index_tip.y:
            gestures.append('pointing_gesture')
        
        return gestures
    
    def _get_shoulder_landmarks(self, pose_landmarks, w: int, h: int) -> Optional[Dict[str, Tuple[int, int]]]:
        """Get shoulder landmark positions"""
        try:
            left_shoulder = pose_landmarks.landmark[11]
            right_shoulder = pose_landmarks.landmark[12]
            
            return {
                'left': (int(left_shoulder.x * w), int(left_shoulder.y * h)),
                'right': (int(right_shoulder.x * w), int(right_shoulder.y * h))
            }
        except:
            return None
    
    def _calculate_body_angle(self, shoulders: Dict[str, Tuple[int, int]]) -> float:
        """Calculate body lean angle"""
        left_shoulder = shoulders['left']
        right_shoulder = shoulders['right']
        
        dx = right_shoulder[0] - left_shoulder[0]
        dy = right_shoulder[1] - left_shoulder[1]
        
        return math.degrees(math.atan2(dy, dx))
    
    def _calculate_pose_deviation(self, current_pose: Dict[str, Tuple[int, int]], 
                                baseline_pose: Dict[str, Tuple[int, int]]) -> float:
        """Calculate deviation from baseline pose"""
        current_angle = self._calculate_body_angle(current_pose)
        baseline_angle = self._calculate_body_angle(baseline_pose)
        
        return abs(current_angle - baseline_angle) / 180.0  # Normalize to 0-1
    
    def analyze_video_file(self, video_path: str) -> Dict[str, Any]:
        """Analyze a complete video file for cheat detection"""
        logger.info(f"Starting MediaPipe analysis of video: {video_path}")
        
        cap = cv2.VideoCapture(video_path)
        if not cap.isOpened():
            logger.error(f"Could not open video file: {video_path}")
            return {'error': 'Could not open video file'}
        
        # Reset analysis state
        self.analysis_data = []
        self.suspicious_events = []
        self.frame_count = 0
        self.face_absent_count = 0
        self.baseline_pose = None
        
        frame_rate = cap.get(cv2.CAP_PROP_FPS)
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        
        logger.info(f"Video info: {total_frames} frames at {frame_rate} FPS")
        
        try:
            while True:
                ret, frame = cap.read()
                if not ret:
                    break
                
                # Calculate timestamp
                timestamp = self.frame_count / frame_rate
                
                # Analyze frame (sample every 5th frame for performance)
                if self.frame_count % 5 == 0:
                    self.analyze_frame(frame, timestamp)
                
                # Progress logging
                if self.frame_count % 100 == 0:
                    progress = (self.frame_count / total_frames) * 100
                    logger.info(f"Analysis progress: {progress:.1f}%")
        
        except Exception as e:
            logger.error(f"Error during video analysis: {e}")
        
        finally:
            cap.release()
        
        # Generate summary report
        summary = self._generate_analysis_summary()
        logger.info(f"MediaPipe analysis completed. Suspicious events: {len(self.suspicious_events)}")
        
        return summary
    
    def _generate_analysis_summary(self) -> Dict[str, Any]:
        """Generate comprehensive analysis summary"""
        if not self.analysis_data:
            return {'error': 'No analysis data available'}
        
        # Calculate statistics
        total_frames_analyzed = len(self.analysis_data)
        total_suspicious_events = len(self.suspicious_events)
        
        # Count event types
        event_counts = {}
        for event in self.suspicious_events:
            event_type = event['event']
            event_counts[event_type] = event_counts.get(event_type, 0) + 1
        
        # Calculate average cheat score
        cheat_scores = [frame['cheat_score'] for frame in self.analysis_data]
        avg_cheat_score = sum(cheat_scores) / len(cheat_scores) if cheat_scores else 0
        max_cheat_score = max(cheat_scores) if cheat_scores else 0
        
        # Face detection statistics
        face_detection_frames = sum(1 for frame in self.analysis_data 
                                  if not frame['face_analysis'].get('no_face_detected', True))
        face_detection_rate = face_detection_frames / total_frames_analyzed if total_frames_analyzed > 0 else 0
        
        # Generate risk assessment
        risk_level = self._assess_risk_level(avg_cheat_score, total_suspicious_events, total_frames_analyzed)
        
        return {
            'analysis_summary': {
                'total_frames_analyzed': total_frames_analyzed,
                'total_suspicious_events': total_suspicious_events,
                'face_detection_rate': face_detection_rate,
                'average_cheat_score': avg_cheat_score,
                'maximum_cheat_score': max_cheat_score,
                'risk_level': risk_level
            },
            'event_breakdown': event_counts,
            'suspicious_events': self.suspicious_events,
            'detailed_analysis': self.analysis_data[-10:],  # Last 10 frames for detail
            'recommendations': self._generate_recommendations(event_counts, avg_cheat_score)
        }
    
    def _assess_risk_level(self, avg_score: float, event_count: int, total_frames: int) -> str:
        """Assess overall risk level"""
        event_rate = event_count / total_frames if total_frames > 0 else 0
        
        if avg_score > 0.7 or event_rate > 0.3:
            return 'HIGH'
        elif avg_score > 0.4 or event_rate > 0.15:
            return 'MEDIUM'
        elif avg_score > 0.2 or event_rate > 0.05:
            return 'LOW'
        else:
            return 'MINIMAL'
    
    def _generate_recommendations(self, event_counts: Dict[str, int], avg_score: float) -> List[str]:
        """Generate recommendations based on analysis"""
        recommendations = []
        
        if event_counts.get('multiple_faces_detected', 0) > 0:
            recommendations.append("Multiple faces detected - ensure only the candidate is visible")
        
        if event_counts.get('prolonged_face_absence', 0) > 0:
            recommendations.append("Face not visible for extended periods - check camera positioning")
        
        if event_counts.get('head_turned_away', 0) > 5:
            recommendations.append("Frequent head turning detected - possible external assistance")
        
        if event_counts.get('hands_near_face', 0) > 10:
            recommendations.append("Hands frequently near face - possible note reading or communication")
        
        if avg_score > 0.5:
            recommendations.append("High average cheat score - manual review recommended")
        
        if not recommendations:
            recommendations.append("No significant suspicious behavior detected")
        
        return recommendations
    
    def cleanup(self):
        """Clean up MediaPipe resources"""
        try:
            if hasattr(self, 'face_detection'):
                self.face_detection.close()
            if hasattr(self, 'face_mesh'):
                self.face_mesh.close()
            if hasattr(self, 'hands'):
                self.hands.close()
            if hasattr(self, 'pose'):
                self.pose.close()
            logger.info("MediaPipe analyzer cleaned up successfully")
        except Exception as e:
            logger.error(f"Error during MediaPipe cleanup: {e}")

# Global analyzer instance
mediapipe_analyzer = MediaPipeVideoAnalyzer()

def analyze_video_with_mediapipe(video_path: str) -> Dict[str, Any]:
    """Analyze video file using MediaPipe"""
    return mediapipe_analyzer.analyze_video_file(video_path)

def get_live_frame_analysis(frame: np.ndarray) -> Dict[str, Any]:
    """Analyze live frame using MediaPipe"""
    return mediapipe_analyzer.analyze_frame(frame)

if __name__ == "__main__":
    # Test the analyzer
    import sys
    
    if len(sys.argv) > 1:
        video_path = sys.argv[1]
        print(f"Analyzing video: {video_path}")
        
        result = analyze_video_with_mediapipe(video_path)
        
        print("\n=== MediaPipe Analysis Results ===")
        print(json.dumps(result, indent=2, default=str))
    else:
        print("Usage: python mediapipe_analyzer.py <video_path>")
