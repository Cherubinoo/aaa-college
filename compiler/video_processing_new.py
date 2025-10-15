"""
Enhanced Video Processing with MediaPipe Face Mesh Overlay
Records video with face mesh landmarks drawn on frames
"""

import cv2
import numpy as np
import os
import time
import threading
import logging
from datetime import datetime
from typing import Optional, Dict, Any, Callable, List
import mediapipe as mp

logger = logging.getLogger(__name__)

class VideoProcessor:
    """
    Enhanced video processor with MediaPipe face mesh overlay
    Records video with face detection and landmarks visualization
    """
    
    def __init__(self, camera_index: int = 0, output_dir: str = "recordings"):
        """Initialize video processor with MediaPipe face mesh"""
        self.camera_index = camera_index
        self.output_dir = output_dir
        self.camera = None
        self.is_recording = False
        self.video_writer = None
        self.recording_thread = None
        self.frame_count = 0
        self.start_time = None
        self.callbacks = []
        self._current_filepath = None
        self._last_auto_save = None
        self._auto_save_interval = 15  # seconds
        
        # Video settings - MP4 with H264
        self.fps = 20
        self.frame_width = 640
        self.frame_height = 480
        
        # Initialize MediaPipe Face Mesh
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
            logger.info("✅ MediaPipe Face Mesh initialized for video overlay")
        except Exception as e:
            logger.error(f"❌ Failed to initialize MediaPipe: {e}")
            self.face_mesh = None
        
        # Try codecs in order - prefer MP4
        self.codec = None
        self.codec_name = None
        self.file_extension = None
        
        codec_options = [
            ('mp4v', 'MP4V', '.mp4'),  # MPEG-4 Part 2
            ('avc1', 'H264', '.mp4'),  # H.264
            ('X264', 'X264', '.mp4'),  # x264
            ('XVID', 'XVID', '.avi'),  # XVID
            ('MJPG', 'MJPG', '.avi'),  # Motion JPEG fallback
        ]
        
        for codec_str, name, ext in codec_options:
            try:
                test_codec = cv2.VideoWriter_fourcc(*codec_str)
                test_file = f'test_codec{ext}'
                test_writer = cv2.VideoWriter(test_file, test_codec, self.fps, 
                                             (self.frame_width, self.frame_height))
                if test_writer.isOpened():
                    test_writer.release()
                    if os.path.exists(test_file):
                        os.remove(test_file)
                    self.codec = test_codec
                    self.codec_name = name
                    self.file_extension = ext
                    logger.info(f"✅ Using video codec: {name} ({codec_str}) with {ext} format")
                    break
            except Exception as e:
                logger.debug(f"Codec {codec_str} not available: {e}")
                continue
        
        if self.codec is None:
            logger.error("❌ No suitable video codec found!")
            raise RuntimeError("Failed to find suitable video codec")
        
        # Initialize camera
        try:
            self.camera = cv2.VideoCapture(self.camera_index)
            if not self.camera.isOpened():
                raise RuntimeError(f"Failed to open camera {self.camera_index}")
            
            # Set camera properties
            self.camera.set(cv2.CAP_PROP_FRAME_WIDTH, self.frame_width)
            self.camera.set(cv2.CAP_PROP_FRAME_HEIGHT, self.frame_height)
            self.camera.set(cv2.CAP_PROP_FPS, self.fps)
            
            logger.info(f"✅ Camera {self.camera_index} initialized successfully")
        except Exception as e:
            logger.error(f"❌ Failed to initialize camera: {e}")
            self.camera = None
    
    def draw_face_mesh(self, frame, face_landmarks):
        """Draw face mesh landmarks on frame"""
        if not self.face_mesh or not self.mp_drawing:
            return frame
        
        try:
            # Draw face mesh tessellation
            self.mp_drawing.draw_landmarks(
                image=frame,
                landmark_list=face_landmarks,
                connections=self.mp_face_mesh.FACEMESH_TESSELATION,
                landmark_drawing_spec=None,
                connection_drawing_spec=self.mp_drawing_styles.get_default_face_mesh_tesselation_style()
            )
            
            # Draw face mesh contours
            self.mp_drawing.draw_landmarks(
                image=frame,
                landmark_list=face_landmarks,
                connections=self.mp_face_mesh.FACEMESH_CONTOURS,
                landmark_drawing_spec=None,
                connection_drawing_spec=self.mp_drawing_styles.get_default_face_mesh_contours_style()
            )
            
            # Draw irises
            self.mp_drawing.draw_landmarks(
                image=frame,
                landmark_list=face_landmarks,
                connections=self.mp_face_mesh.FACEMESH_IRISES,
                landmark_drawing_spec=None,
                connection_drawing_spec=self.mp_drawing_styles.get_default_face_mesh_iris_connections_style()
            )
        except Exception as e:
            logger.error(f"Error drawing face mesh: {e}")
        
        return frame
    
    def process_frame_with_mesh(self, frame):
        """Process frame with MediaPipe face mesh overlay"""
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
                    frame = self.draw_face_mesh(frame, face_landmarks)
                
                # Add status text
                num_faces = len(results.multi_face_landmarks)
                cv2.putText(frame, f'Faces: {num_faces}', (10, 30),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
            else:
                # No face detected warning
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
            logger.error(f"Error processing frame with mesh: {e}")
        
        return frame
    
    def _recording_loop(self):
        """Main recording loop with face mesh overlay"""
        logger.info("📹 Video recording started with MediaPipe face mesh")
        
        while self.is_recording and self.camera is not None:
            ret, frame = self.camera.read()
            if not ret:
                logger.warning("Failed to read frame from camera")
                break
            
            # Process frame with MediaPipe face mesh overlay
            processed_frame = self.process_frame_with_mesh(frame)
            
            # Write frame to video file
            if self.video_writer is not None:
                success = self.video_writer.write(processed_frame)
                if not success and self.frame_count % 100 == 0:
                    logger.warning(f"Failed to write frame {self.frame_count}")
            
            self.frame_count += 1
            
            # Periodic logging
            current_time = time.time()
            if (self._last_auto_save is None or 
                (current_time - self._last_auto_save) >= self._auto_save_interval):
                self._last_auto_save = current_time
                duration = current_time - self.start_time if self.start_time else 0
                logger.info(f"📊 Recording: {self.frame_count} frames, {duration:.1f}s")
            
            # Control frame rate
            time.sleep(1.0 / self.fps)
        
        logger.info("📹 Video recording stopped")
    
    def start_recording(self, session_id: str = None) -> bool:
        """Start video recording with face mesh overlay"""
        if self.is_recording:
            logger.warning("Recording is already in progress")
            return False
        
        if self.camera is None:
            logger.error("Camera not initialized")
            return False
        
        try:
            # Generate filename
            if session_id is None:
                session_id = datetime.now().strftime("%Y%m%d_%H%M%S")
            
            filename = f"exam_recording_{session_id}_mediapipe{self.file_extension}"
            filepath = os.path.join(self.output_dir, filename)
            
            # Ensure directory exists
            os.makedirs(self.output_dir, exist_ok=True)
            logger.info(f"📁 Recording will be saved to: {filepath}")
            
            # Initialize video writer
            self.video_writer = cv2.VideoWriter(
                filepath,
                self.codec,
                self.fps,
                (self.frame_width, self.frame_height)
            )
            
            if not self.video_writer.isOpened():
                logger.error("Failed to open video writer")
                return False
            
            self._current_filepath = filepath
            self.is_recording = True
            self.frame_count = 0
            self.start_time = time.time()
            self._last_auto_save = None
            
            # Start recording thread
            self.recording_thread = threading.Thread(target=self._recording_loop, daemon=True)
            self.recording_thread.start()
            
            logger.info(f"✅ Video recording started: {filename}")
            return True
            
        except Exception as e:
            logger.error(f"Error starting recording: {e}")
            return False
    
    def stop_recording(self) -> Optional[str]:
        """Stop video recording and return filepath"""
        logger.info("🛑 Stopping video recording...")
        
        if not self.is_recording:
            logger.warning("No recording in progress")
            return None
        
        try:
            self.is_recording = False
            
            # Wait for thread to finish
            if self.recording_thread is not None:
                self.recording_thread.join(timeout=5.0)
            
            # Release video writer
            if self.video_writer is not None:
                self.video_writer.release()
                self.video_writer = None
                
                # Verify file
                if hasattr(self, '_current_filepath') and os.path.exists(self._current_filepath):
                    file_size = os.path.getsize(self._current_filepath)
                    logger.info(f"✅ Video saved: {self._current_filepath} ({file_size/1024:.2f} KB)")
                    
                    if file_size == 0:
                        logger.error("⚠️ Video file is empty!")
                else:
                    logger.error("❌ Video file does not exist!")
            
            duration = time.time() - self.start_time if self.start_time else 0
            logger.info(f"📊 Recording complete: {self.frame_count} frames, {duration:.2f}s")
            
            return self._current_filepath if hasattr(self, '_current_filepath') else None
            
        except Exception as e:
            logger.error(f"Error stopping recording: {e}")
            return None
    
    def cleanup(self):
        """Clean up resources"""
        logger.info("🧹 Cleaning up video processor...")
        
        if self.is_recording:
            self.stop_recording()
        
        if self.camera is not None:
            self.camera.release()
            self.camera = None
        
        if self.face_mesh is not None:
            self.face_mesh.close()
            self.face_mesh = None
        
        logger.info("✅ Video processor cleaned up")
    
    def __del__(self):
        """Destructor"""
        self.cleanup()
