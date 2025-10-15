"""
Video Processing Module for Exam Monitoring
Handles webcam capture, recording, and analysis during exams
With MediaPipe Face Mesh Overlay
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

# Import MediaPipe for face mesh overlay
try:
    import mediapipe as mp
    MEDIAPIPE_AVAILABLE = True
    logger.info("MediaPipe imported for face mesh overlay on videos")
except ImportError:
    MEDIAPIPE_AVAILABLE = False
    logger.warning("MediaPipe not available - videos will not have face mesh overlay")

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
        
        # Video analysis now handled by Google Face Mesh detector
        # See face_mesh_detector.py for head movement detection
        
        # Create output directory if it doesn't exist
        os.makedirs(self.output_dir, exist_ok=True)
        
        # Video settings
        self.fps = 20  # Increased for smoother video
        self.frame_width = 640
        self.frame_height = 480
        
        # Use H264 codec for better compatibility and smaller file size
        # Fallback to MJPG if H264 not available
        self.codec = None
        self.codec_name = None
        
        # Try codecs in order of preference for MP4
        # mp4v works best for cross-platform MP4 compatibility
        codec_options = [
            ('mp4v', 'MP4V'),  # MPEG-4 Part 2 - best for MP4
            ('avc1', 'H264'),  # H264 - best compression but needs library
            ('X264', 'H264'),  # Alternative H264
            ('MJPG', 'MJPG'),  # Motion JPEG fallback
        ]
        
        for codec_str, name in codec_options:
            try:
                test_codec = cv2.VideoWriter_fourcc(*codec_str)
                # Test if codec actually works
                test_file = 'test_codec.mp4'
                test_writer = cv2.VideoWriter(test_file, test_codec, self.fps, (self.frame_width, self.frame_height))
                if test_writer.isOpened():
                    test_writer.release()
                    if os.path.exists(test_file):
                        os.remove(test_file)
                    self.codec = test_codec
                    self.codec_name = name
                    logger.info(f"✅ Using video codec: {name} ({codec_str})")
                    break
            except Exception as e:
                logger.warning(f"Codec {codec_str} test failed: {e}")
        
        if self.codec is None:
            # Ultimate fallback - use mp4v
            self.codec = cv2.VideoWriter_fourcc(*'mp4v')
            self.codec_name = 'MP4V'
            logger.warning("⚠️ Using fallback MP4V codec")
        
        # Detection settings
        self.face_cascade = None
        self.eye_cascade = None
        self.load_cascades()
        
        # Initialize MediaPipe Face Mesh for overlay
        self.face_mesh = None
        self.mp_face_mesh = None
        self.mp_drawing = None
        self.mp_drawing_styles = None
        if MEDIAPIPE_AVAILABLE:
            try:
                self.mp_face_mesh = mp.solutions.face_mesh
                self.mp_drawing = mp.solutions.drawing_utils
                self.mp_drawing_styles = mp.solutions.drawing_styles
                self.face_mesh = self.mp_face_mesh.FaceMesh(
                    max_num_faces=2,
                    refine_landmarks=True,
                    min_detection_confidence=0.5,
                    min_tracking_confidence=0.5
                )
                logger.info("MediaPipe Face Mesh initialized for video overlay")
            except Exception as e:
                logger.warning(f"Could not initialize MediaPipe: {e}")
                self.face_mesh = None
        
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
        
        # Video analysis replaced with Google Face Mesh detection
        logger.info("Video processor initialized - using Google Face Mesh for analysis")
    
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
    
    def add_face_mesh_overlay(self, frame):
        """Add MediaPipe face mesh overlay to frame"""
        if not self.face_mesh:
            return frame
        
        try:
            # Convert BGR to RGB
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            
            # Process with MediaPipe
            results = self.face_mesh.process(rgb_frame)
            
            # Draw face mesh if detected
            if results.multi_face_landmarks:
                for face_landmarks in results.multi_face_landmarks:
                    # Draw mesh tessellation
                    self.mp_drawing.draw_landmarks(
                        image=frame,
                        landmark_list=face_landmarks,
                        connections=self.mp_face_mesh.FACEMESH_TESSELATION,
                        landmark_drawing_spec=None,
                        connection_drawing_spec=self.mp_drawing_styles.get_default_face_mesh_tesselation_style()
                    )
                    
                    # Draw contours
                    self.mp_drawing.draw_landmarks(
                        image=frame,
                        landmark_list=face_landmarks,
                        connections=self.mp_face_mesh.FACEMESH_CONTOURS,
                        landmark_drawing_spec=None,
                        connection_drawing_spec=self.mp_drawing_styles.get_default_face_mesh_contours_style()
                    )
                
                # Add face count
                num_faces = len(results.multi_face_landmarks)
                cv2.putText(frame, f'Faces: {num_faces}', (10, 30),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
            else:
                # No face warning
                cv2.putText(frame, 'No Face Detected!', (10, 30),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
            
            # Add timestamp
            timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            cv2.putText(frame, timestamp, (10, frame.shape[0] - 10),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
            
            # Add recording indicator
            cv2.circle(frame, (frame.shape[1] - 30, 30), 10, (0, 0, 255), -1)
            cv2.putText(frame, 'REC', (frame.shape[1] - 70, 35),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 255), 2)
            
        except Exception as e:
            logger.error(f"Error adding face mesh overlay: {e}")
        
        return frame
    
    def _recording_loop(self):
        """Main recording loop that runs in a separate thread"""
        logger.info("Video recording started with MediaPipe face mesh overlay")
        
        while self.is_recording and self.camera is not None:
            ret, frame = self.camera.read()
            if not ret:
                logger.warning("Failed to read frame from camera")
                break
            
            # Add MediaPipe face mesh overlay to frame
            frame = self.add_face_mesh_overlay(frame)
            
            # Detect faces and eyes (for callbacks)
            detection_data = self.detect_faces_and_eyes(frame)
            
            # Advanced analysis now handled by Google Face Mesh detector
            # See face_mesh_detector.py for real-time head movement detection
            
            # Call all registered callbacks
            for callback in self.callbacks:
                try:
                    callback(detection_data)
                except Exception as e:
                    logger.error(f"Error in callback: {e}")
            
            # Write frame with overlay to video file
            if self.video_writer is not None:
                success = self.video_writer.write(frame)
                if not success and self.frame_count % 100 == 0:  # Log every 100 frames to avoid spam
                    logger.warning(f"Failed to write frame {self.frame_count}")
            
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
            
            # Always use MP4 extension for better compatibility
            extension = '.mp4'
            suffix = '_mediapipe' if self.face_mesh else ''
            filename = f"exam_recording_{session_id}{suffix}{extension}"
            filepath = os.path.join(self.output_dir, filename)
            
            # Ensure directory exists
            os.makedirs(self.output_dir, exist_ok=True)
            logger.info(f"Recording will be saved to: {filepath}")
            
            # Initialize video writer
            self.video_writer = cv2.VideoWriter(
                filepath, 
                self.codec, 
                self.fps, 
                (self.frame_width, self.frame_height)
            )
            
            # Verify video writer is properly initialized
            if self.video_writer is None or not self.video_writer.isOpened():
                logger.error(f"Failed to initialize video writer for {filepath}")
                logger.error(f"Codec: {self.codec}, FPS: {self.fps}, Resolution: {self.frame_width}x{self.frame_height}")
                # Try fallback with mp4v codec (most compatible)
                self.video_writer = cv2.VideoWriter(
                    filepath,
                    cv2.VideoWriter_fourcc(*'mp4v'),
                    self.fps,
                    (self.frame_width, self.frame_height)
                )
                if self.video_writer is None or not self.video_writer.isOpened():
                    logger.error("Failed to initialize video writer even with mp4v fallback")
                    return False
                else:
                    self._current_filepath = filepath
                    logger.warning(f"Using mp4v codec fallback: {filepath}")
            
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
        logger.info("Attempting to stop video recording...")
        
        if not self.is_recording:
            logger.warning("No recording in progress")
            return None
        
        try:
            # Stop recording
            self.is_recording = False
            logger.info("Recording flag set to False")
            
            # Wait for recording thread to finish
            if self.recording_thread is not None:
                logger.info("Waiting for recording thread to finish...")
                self.recording_thread.join(timeout=5.0)
                logger.info("Recording thread finished")
            
            # Release video writer and verify file was created
            if self.video_writer is not None:
                logger.info("Releasing video writer...")
                self.video_writer.release()
                self.video_writer = None
                
                # Verify the file was actually created and has content
                if hasattr(self, '_current_filepath'):
                    logger.info(f"Checking file: {self._current_filepath}")
                    if os.path.exists(self._current_filepath):
                        file_size = os.path.getsize(self._current_filepath)
                        logger.info(f"✅ Video file saved: {self._current_filepath} (Size: {file_size/1024:.2f} KB)")
                        if file_size == 0:
                            logger.error("⚠️ Warning: Video file is empty!")
                    else:
                        logger.error(f"❌ Video file does not exist: {self._current_filepath}")
                else:
                    logger.error("❌ No filepath stored in _current_filepath")
            else:
                logger.warning("No video writer was active")
            
            # Calculate recording duration
            duration = time.time() - self.start_time if self.start_time else 0
            
            logger.info(f"Video recording stopped. Duration: {duration:.2f}s, Frames: {self.frame_count}")
            
            # Return the recorded file path
            if hasattr(self, '_current_filepath'):
                logger.info(f"Returning filepath: {self._current_filepath}")
                return self._current_filepath
            
            logger.warning("No filepath to return")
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
            
            # Face Mesh cleanup handled by face_mesh_detector.py
            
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
        logger.info(f"Attempting to initialize video monitoring for session: {session_id}")
        
        # Initialize camera
        if not video_processor.initialize_camera():
            logger.error("Failed to initialize camera")
            return False
        logger.info("Camera initialized successfully")
        
        # Start recording
        if not video_processor.start_recording(session_id):
            logger.error("Failed to start recording")
            return False
        logger.info("Recording started successfully")
        
        logger.info(f"Video monitoring initialized successfully for session: {session_id}")
        return True
        
    except Exception as e:
        logger.error(f"Error initializing video monitoring: {e}", exc_info=True)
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
