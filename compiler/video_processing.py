"""
Video Processing Module for Exam Monitoring
Handles webcam capture, recording, and analysis during exams
"""

import cv2
import numpy as np
import threading
import time
import os
import logging
from datetime import datetime
from typing import Optional, Callable, Dict, Any
from pathlib import Path

# Configure logging
logger = logging.getLogger(__name__)

try:
    from mediapipe_analyzer import MediaPipeVideoAnalyzer, get_live_frame_analysis
except ImportError:
    # Fallback if running from different directory
    try:
        import sys
        sys.path.append(os.path.dirname(__file__))
        from mediapipe_analyzer import MediaPipeVideoAnalyzer, get_live_frame_analysis
    except ImportError:
        # MediaPipe not available - disable advanced analysis
        logger.warning("MediaPipe not available - advanced video analysis disabled")
        MediaPipeVideoAnalyzer = None
        get_live_frame_analysis = None

class VideoProcessor:
    """Handles video capture and processing for exam monitoring"""
    
    def __init__(self, output_dir: str = None):
        # Use relative path by default, or custom path from environment
        if output_dir is None:
            # Get path relative to this file's location
            base_path = Path(__file__).parent
            output_dir = str(base_path / 'recordings')
        self.output_dir = os.path.abspath(output_dir)
        self.camera = None
        self.is_recording = False
        self.recording_thread = None
        self.video_writer = None
        self.frame_count = 0
        self.start_time = None
        self.callbacks = []
        
        # Auto-save settings to preserve recordings if tab closes
        self._current_filepath = None
        self._auto_save_interval = 15  # Auto-save every 15 seconds (for 5-min test)
        self._last_auto_save = None
        
        # MediaPipe integration for advanced analysis
        self.mediapipe_analyzer = None
        self.enable_mediapipe = True
        self.mediapipe_analysis_data = []
        
        # Create output directory if it doesn't exist
        os.makedirs(self.output_dir, exist_ok=True)
        
        # Video settings
        self.fps = 15  # Frames per second
        self.frame_width = 640
        self.frame_height = 480
        self.codec = cv2.VideoWriter_fourcc(*'XVID')
        
        # Detection settings
        self.face_cascade = None
        self.eye_cascade = None
        self.load_cascades()
        
    def load_cascades(self):
        """Load OpenCV cascade classifiers for face and eye detection"""
        try:
            # Try to load from OpenCV data directory
            cascade_path = cv2.data.haarcascades
            self.face_cascade = cv2.CascadeClassifier(
                os.path.join(cascade_path, 'haarcascade_frontalface_default.xml')
            )
            self.eye_cascade = cv2.CascadeClassifier(
                os.path.join(cascade_path, 'haarcascade_eye.xml')
            )
            logger.info("Face and eye detection cascades loaded successfully")
        except Exception as e:
            logger.warning(f"Could not load cascade classifiers: {e}")
            self.face_cascade = None
            self.eye_cascade = None
        
        # Initialize MediaPipe analyzer
        if self.enable_mediapipe and MediaPipeVideoAnalyzer:
            try:
                self.mediapipe_analyzer = MediaPipeVideoAnalyzer()
                logger.info("MediaPipe analyzer initialized successfully")
            except Exception as e:
                logger.warning(f"Could not initialize MediaPipe analyzer: {e}")
                self.enable_mediapipe = False
        else:
            self.enable_mediapipe = False
            logger.info("MediaPipe analyzer not available - using basic OpenCV detection")
    
    def initialize_camera(self, camera_index: int = 0) -> bool:
        """Initialize the camera for video capture"""
        try:
            self.camera = cv2.VideoCapture(camera_index)
            if not self.camera.isOpened():
                logger.error(f"Could not open camera {camera_index}")
                return False
            
            # Set camera properties
            self.camera.set(cv2.CAP_PROP_FRAME_WIDTH, self.frame_width)
            self.camera.set(cv2.CAP_PROP_FRAME_HEIGHT, self.frame_height)
            self.camera.set(cv2.CAP_PROP_FPS, self.fps)
            
            logger.info(f"Camera {camera_index} initialized successfully")
            return True
            
        except Exception as e:
            logger.error(f"Error initializing camera: {e}")
            return False
    
    def detect_faces_and_eyes(self, frame) -> Dict[str, Any]:
        """Detect faces and eyes in the frame for monitoring"""
        detection_data = {
            'faces_detected': 0,
            'eyes_detected': 0,
            'face_centers': [],
            'eye_centers': [],
            'timestamp': datetime.now().isoformat()
        }
        
        if self.face_cascade is None:
            return detection_data
        
        try:
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            
            # Detect faces
            faces = self.face_cascade.detectMultiScale(
                gray, 
                scaleFactor=1.1, 
                minNeighbors=5, 
                minSize=(30, 30)
            )
            
            detection_data['faces_detected'] = len(faces)
            
            for (x, y, w, h) in faces:
                # Calculate face center
                center_x = x + w // 2
                center_y = y + h // 2
                detection_data['face_centers'].append((center_x, center_y))
                
                # Draw rectangle around face
                cv2.rectangle(frame, (x, y), (x+w, y+h), (255, 0, 0), 2)
                
                # Detect eyes within face region
                if self.eye_cascade is not None:
                    roi_gray = gray[y:y+h, x:x+w]
                    eyes = self.eye_cascade.detectMultiScale(roi_gray)
                    
                    for (ex, ey, ew, eh) in eyes:
                        # Calculate eye center relative to frame
                        eye_center_x = x + ex + ew // 2
                        eye_center_y = y + ey + eh // 2
                        detection_data['eye_centers'].append((eye_center_x, eye_center_y))
                        
                        # Draw rectangle around eye
                        cv2.rectangle(frame, (x+ex, y+ey), (x+ex+ew, y+ey+eh), (0, 255, 0), 2)
            
            detection_data['eyes_detected'] = len(detection_data['eye_centers'])
            
        except Exception as e:
            logger.error(f"Error in face/eye detection: {e}")
        
        return detection_data
    
    def add_callback(self, callback: Callable):
        """Add a callback function to be called with detection data"""
        self.callbacks.append(callback)
    
    def _recording_loop(self):
        """Main recording loop that runs in a separate thread"""
        logger.info("Video recording started")
        
        while self.is_recording and self.camera is not None:
            ret, frame = self.camera.read()
            if not ret:
                logger.warning("Failed to read frame from camera")
                break
            
            # Detect faces and eyes
            detection_data = self.detect_faces_and_eyes(frame)
            
            # MediaPipe analysis for advanced cheat detection
            if self.enable_mediapipe and self.mediapipe_analyzer:
                try:
                    # Analyze every 3rd frame for performance
                    if self.frame_count % 3 == 0:
                        mediapipe_data = self.mediapipe_analyzer.analyze_frame(frame)
                        detection_data['mediapipe_analysis'] = mediapipe_data
                        self.mediapipe_analysis_data.append(mediapipe_data)
                        
                        # Log suspicious events
                        if mediapipe_data.get('suspicious_events'):
                            logger.warning(f"Suspicious behavior detected: {mediapipe_data['suspicious_events']}")
                            
                except Exception as e:
                    logger.error(f"Error in MediaPipe analysis: {e}")
            
            # Call all registered callbacks
            for callback in self.callbacks:
                try:
                    callback(detection_data)
                except Exception as e:
                    logger.error(f"Error in callback: {e}")
            
            # Write frame to video file
            if self.video_writer is not None:
                self.video_writer.write(frame)
            
            self.frame_count += 1
            
            # Periodic logging for monitoring (removed risky auto-save that reopened file)
            # Note: OpenCV VideoWriter doesn't support safe mid-recording saves
            # The file is properly saved when stop_recording() is called
            current_time = time.time()
            if (self._last_auto_save is None or 
                (current_time - self._last_auto_save) >= self._auto_save_interval):
                self._last_auto_save = current_time
                duration = current_time - self.start_time if self.start_time else 0
                logger.info(f"Recording progress: {self.frame_count} frames, {duration:.1f}s")
            
            
            # Control frame rate
            time.sleep(1.0 / self.fps)
        
        logger.info("Video recording stopped")
    
    def start_recording(self, session_id: str = None) -> bool:
        """Start video recording"""
        if self.is_recording:
            logger.warning("Recording is already in progress")
            return False
        
        if self.camera is None:
            logger.error("Camera not initialized")
            return False
        
        try:
            # Generate filename with timestamp
            if session_id is None:
                session_id = datetime.now().strftime("%Y%m%d_%H%M%S")
            
            filename = f"exam_recording_{session_id}.avi"
            filepath = os.path.join(self.output_dir, filename)
            
            # Initialize video writer
            self.video_writer = cv2.VideoWriter(
                filepath, 
                self.codec, 
                self.fps, 
                (self.frame_width, self.frame_height)
            )
            
            if not self.video_writer.isOpened():
                logger.error("Could not initialize video writer")
                return False
            
            # Start recording
            self.is_recording = True
            self.frame_count = 0
            self.start_time = time.time()
            self._current_filepath = filepath
            self._last_auto_save = time.time()  # Initialize auto-save timer
            
            # Start recording thread
            self.recording_thread = threading.Thread(target=self._recording_loop)
            self.recording_thread.daemon = True
            self.recording_thread.start()
            
            logger.info(f"Video recording started: {filepath}")
            return True
            
        except Exception as e:
            logger.error(f"Error starting video recording: {e}")
            return False
    
    def stop_recording(self) -> Optional[str]:
        """Stop video recording and return the filepath"""
        if not self.is_recording:
            logger.warning("No recording in progress")
            return None
        
        try:
            # Stop recording
            self.is_recording = False
            
            # Wait for recording thread to finish
            if self.recording_thread is not None:
                self.recording_thread.join(timeout=5.0)
            
            # Release video writer
            if self.video_writer is not None:
                self.video_writer.release()
                self.video_writer = None
            
            # Calculate recording duration
            duration = time.time() - self.start_time if self.start_time else 0
            
            logger.info(f"Video recording stopped. Duration: {duration:.2f}s, Frames: {self.frame_count}")
            
            # Return the recorded file path
            if hasattr(self, '_current_filepath'):
                return self._current_filepath
            
            return None
            
        except Exception as e:
            logger.error(f"Error stopping video recording: {e}")
            return None
    
    def capture_snapshot(self) -> Optional[np.ndarray]:
        """Capture a single frame from the camera"""
        if self.camera is None:
            logger.error("Camera not initialized")
            return None
        
        try:
            ret, frame = self.camera.read()
            if ret:
                return frame
            else:
                logger.warning("Failed to capture snapshot")
                return None
        except Exception as e:
            logger.error(f"Error capturing snapshot: {e}")
            return None
    
    def get_recording_status(self) -> Dict[str, Any]:
        """Get current recording status and statistics"""
        duration = 0
        if self.start_time:
            duration = time.time() - self.start_time
        
        return {
            'is_recording': self.is_recording,
            'frame_count': self.frame_count,
            'duration': duration,
            'fps': self.fps,
            'resolution': f"{self.frame_width}x{self.frame_height}"
        }
    
    def get_mediapipe_analysis_summary(self) -> Dict[str, Any]:
        """Get summary of MediaPipe analysis results"""
        if not self.mediapipe_analysis_data:
            return {'error': 'No MediaPipe analysis data available'}
        
        try:
            # Calculate statistics
            total_frames = len(self.mediapipe_analysis_data)
            suspicious_frames = sum(1 for frame in self.mediapipe_analysis_data 
                                  if frame.get('suspicious_events'))
            
            # Calculate average cheat score
            cheat_scores = [frame.get('cheat_score', 0) for frame in self.mediapipe_analysis_data]
            avg_cheat_score = sum(cheat_scores) / len(cheat_scores) if cheat_scores else 0
            max_cheat_score = max(cheat_scores) if cheat_scores else 0
            
            # Count event types
            event_counts = {}
            all_events = []
            for frame in self.mediapipe_analysis_data:
                events = frame.get('suspicious_events', [])
                all_events.extend(events)
                for event in events:
                    event_counts[event] = event_counts.get(event, 0) + 1
            
            # Risk assessment
            risk_level = 'MINIMAL'
            if avg_cheat_score > 0.7 or suspicious_frames / total_frames > 0.3:
                risk_level = 'HIGH'
            elif avg_cheat_score > 0.4 or suspicious_frames / total_frames > 0.15:
                risk_level = 'MEDIUM'
            elif avg_cheat_score > 0.2 or suspicious_frames / total_frames > 0.05:
                risk_level = 'LOW'
            
            return {
                'total_frames_analyzed': total_frames,
                'suspicious_frames': suspicious_frames,
                'suspicious_frame_rate': suspicious_frames / total_frames,
                'average_cheat_score': avg_cheat_score,
                'maximum_cheat_score': max_cheat_score,
                'risk_level': risk_level,
                'event_breakdown': event_counts,
                'total_suspicious_events': len(all_events),
                'analysis_enabled': self.enable_mediapipe
            }
        except Exception as e:
            logger.error(f"Error generating MediaPipe summary: {e}")
            return {'error': str(e)}
    
    def analyze_recorded_video(self, video_path: str) -> Dict[str, Any]:
        """Analyze a recorded video file using MediaPipe"""
        if not self.enable_mediapipe:
            return {'error': 'MediaPipe analysis not enabled'}
        
        try:
            analyzer = MediaPipeVideoAnalyzer()
            result = analyzer.analyze_video_file(video_path)
            analyzer.cleanup()
            return result
        except Exception as e:
            logger.error(f"Error analyzing recorded video: {e}")
            return {'error': str(e)}
    
    def cleanup(self):
        """Clean up resources"""
        try:
            # Stop recording if active
            if self.is_recording:
                self.stop_recording()
            
            # Release camera
            if self.camera is not None:
                self.camera.release()
                self.camera = None
            
            # Release video writer
            if self.video_writer is not None:
                self.video_writer.release()
                self.video_writer = None
            
            # Clean up MediaPipe analyzer
            if self.mediapipe_analyzer:
                self.mediapipe_analyzer.cleanup()
                self.mediapipe_analyzer = None
            
            logger.info("Video processor cleaned up successfully")
            
        except Exception as e:
            logger.error(f"Error during cleanup: {e}")
    
    def __del__(self):
        """Destructor to ensure cleanup"""
        self.cleanup()

# Global video processor instance
video_processor = VideoProcessor()

def initialize_video_monitoring(session_id: str = None) -> bool:
    """Initialize video monitoring for an exam session"""
    try:
        # Initialize camera
        if not video_processor.initialize_camera():
            return False
        
        # Start recording
        if not video_processor.start_recording(session_id):
            return False
        
        logger.info(f"Video monitoring initialized for session: {session_id}")
        return True
        
    except Exception as e:
        logger.error(f"Error initializing video monitoring: {e}")
        return False

def stop_video_monitoring() -> Optional[str]:
    """Stop video monitoring and return the recording filepath"""
    try:
        filepath = video_processor.stop_recording()
        video_processor.cleanup()
        logger.info("Video monitoring stopped")
        return filepath
    except Exception as e:
        logger.error(f"Error stopping video monitoring: {e}")
        return None

def get_video_status() -> Dict[str, Any]:
    """Get current video monitoring status"""
    return video_processor.get_recording_status()

# Example callback function for detection data
def log_detection_data(detection_data: Dict[str, Any]):
    """Example callback to log detection data"""
    logger.info(f"Detection: {detection_data['faces_detected']} faces, {detection_data['eyes_detected']} eyes")

if __name__ == "__main__":
    # Test the video processor
    print("Testing Video Processor...")
    
    # Initialize camera
    if video_processor.initialize_camera():
        print("Camera initialized successfully")
        
        # Add callback
        video_processor.add_callback(log_detection_data)
        
        # Start recording
        if video_processor.start_recording("test_session"):
            print("Recording started. Press Ctrl+C to stop.")
            
            try:
                # Record for 10 seconds
                time.sleep(10)
            except KeyboardInterrupt:
                pass
            
            # Stop recording
            filepath = video_processor.stop_recording()
            print(f"Recording saved to: {filepath}")
        
        # Cleanup
        video_processor.cleanup()
    else:
        print("Failed to initialize camera")
