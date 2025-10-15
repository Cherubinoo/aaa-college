"""
Audio Processing Module for Exam Monitoring
Handles microphone capture, recording, and analysis during exams
"""

import pyaudio
import wave
import numpy as np
import threading
import time
import os
import json
from datetime import datetime
import logging
from typing import Optional, Callable, Dict, Any, List
from pathlib import Path
import librosa
from scipy import signal
from scipy.fft import fft, fftfreq

# Configure logging
logger = logging.getLogger(__name__)

class AudioProcessor:
    """Handles audio capture and processing for exam monitoring"""
    
    def __init__(self, output_dir: str = None):
        # Use relative path by default
        if output_dir is None:
            base_path = Path(__file__).parent
            output_dir = str(base_path / 'audio_recordings')
        self.output_dir = output_dir
        self.audio = None
        self.stream = None
        self.is_recording = False
        self.recording_thread = None
        self.audio_data = []
        self.start_time = None
        self.callbacks = []
        
        # Create output directory if it doesn't exist
        os.makedirs(self.output_dir, exist_ok=True)
        
        # Audio settings
        self.chunk_size = 1024
        self.format = pyaudio.paInt16
        self.channels = 1  # Mono
        self.rate = 44100  # Sample rate
        self.record_seconds = 0
        # Default exam duration - record throughout entire exam (no time limit)
        self.default_exam_duration = 0  # 0 = continuous recording until stopped
        
        # Detection settings
        self.silence_threshold = 500  # Amplitude threshold for silence detection
        self.voice_threshold = 1000   # Amplitude threshold for voice detection
        self.noise_threshold = 0.1    # Frequency domain noise threshold
        
        # Initialize PyAudio
        try:
            self.audio = pyaudio.PyAudio()
            logger.info("Audio processor initialized successfully")
        except Exception as e:
            logger.error(f"Error initializing audio processor: {e}")
            self.audio = None
    
    def initialize_microphone(self) -> bool:
        """Initialize the microphone for audio capture"""
        if self.audio is None:
            logger.error("PyAudio not initialized")
            return False
        
        try:
            # Test if default input device is available
            device_count = self.audio.get_device_count()
            if device_count == 0:
                logger.error("No audio devices found")
                return False
            
            # Get default input device info
            default_device = self.audio.get_default_input_device_info()
            logger.info(f"Using audio device: {default_device['name']}")
            
            # Test if we can open a stream
            test_stream = self.audio.open(
                format=self.format,
                channels=self.channels,
                rate=self.rate,
                input=True,
                frames_per_buffer=self.chunk_size
            )
            test_stream.close()
            
            logger.info("Microphone initialized successfully")
            return True
            
        except Exception as e:
            logger.error(f"Error initializing microphone: {e}")
            return False
    
    def add_callback(self, callback: Callable):
        """Add a callback function to be called with audio analysis data"""
        self.callbacks.append(callback)
    
    def analyze_audio_chunk(self, audio_chunk: bytes) -> Dict[str, Any]:
        """Analyze a chunk of audio data for various characteristics"""
        analysis_data = {
            'timestamp': datetime.now().isoformat(),
            'amplitude': 0,
            'is_silent': False,
            'is_voice': False,
            'is_noise': False,
            'frequency_peaks': [],
            'spectral_centroid': 0,
            'zero_crossing_rate': 0,
            'rms_energy': 0
        }
        
        try:
            # Convert bytes to numpy array
            audio_array = np.frombuffer(audio_chunk, dtype=np.int16)
            
            if len(audio_array) == 0:
                return analysis_data
            
            # Calculate amplitude (RMS)
            rms = np.sqrt(np.mean(audio_array**2))
            analysis_data['amplitude'] = float(rms)
            analysis_data['rms_energy'] = float(rms)
            
            # Silence detection
            analysis_data['is_silent'] = rms < self.silence_threshold
            
            # Voice detection
            analysis_data['is_voice'] = rms > self.voice_threshold
            
            # Convert to float for frequency analysis
            audio_float = audio_array.astype(np.float32) / 32768.0
            
            # Frequency domain analysis
            fft_data = fft(audio_float)
            freqs = fftfreq(len(audio_float), 1/self.rate)
            
            # Get positive frequencies only
            positive_freqs = freqs[:len(freqs)//2]
            positive_fft = np.abs(fft_data[:len(fft_data)//2])
            
            # Find frequency peaks
            peak_indices = signal.find_peaks(positive_fft, height=np.max(positive_fft) * 0.1)[0]
            peak_freqs = positive_freqs[peak_indices]
            analysis_data['frequency_peaks'] = peak_freqs.tolist()
            
            # Spectral centroid (brightness of sound)
            if np.sum(positive_fft) > 0:
                spectral_centroid = np.sum(positive_freqs * positive_fft) / np.sum(positive_fft)
                analysis_data['spectral_centroid'] = float(spectral_centroid)
            
            # Zero crossing rate (measure of noisiness)
            zero_crossings = np.sum(np.diff(np.sign(audio_float)) != 0)
            zcr = zero_crossings / len(audio_float)
            analysis_data['zero_crossing_rate'] = float(zcr)
            
            # Noise detection based on high zero crossing rate and low spectral centroid
            analysis_data['is_noise'] = (zcr > 0.1 and analysis_data['spectral_centroid'] < 1000)
            
        except Exception as e:
            logger.error(f"Error analyzing audio chunk: {e}")
        
        return analysis_data
    
    def _recording_loop(self):
        """Main recording loop that runs in a separate thread"""
        logger.info("Audio recording started")
        
        try:
            self.stream = self.audio.open(
                format=self.format,
                channels=self.channels,
                rate=self.rate,
                input=True,
                frames_per_buffer=self.chunk_size
            )
            
            while self.is_recording:
                try:
                    # Read audio data
                    audio_chunk = self.stream.read(self.chunk_size, exception_on_overflow=False)
                    self.audio_data.append(audio_chunk)
                    
                    # Auto-save functionality to preserve recording if tab closes
                    current_time = time.time()
                    if (hasattr(self, '_last_auto_save') and 
                        (current_time - self._last_auto_save) >= self._auto_save_interval):
                        try:
                            # Save current audio data to temporary file
                            if self.audio_data and hasattr(self, '_current_session_id'):
                                temp_filename = f"temp_audio_{self._current_session_id}_{int(current_time)}.wav"
                                temp_filepath = os.path.join(self.output_dir, temp_filename)
                                
                                # Save current audio data
                                with wave.open(temp_filepath, 'wb') as wf:
                                    wf.setnchannels(self.channels)
                                    wf.setsampwidth(self.audio.get_sample_size(self.format))
                                    wf.setframerate(self.rate)
                                    wf.writeframes(b''.join(self.audio_data))
                                
                                self._last_auto_save = current_time
                                logger.debug(f"Auto-saved audio to: {temp_filepath}")
                        except Exception as e:
                            logger.error(f"Error during audio auto-save: {e}")
                    
                    # Analyze the audio chunk
                    analysis_data = self.analyze_audio_chunk(audio_chunk)
                    
                    # Call all registered callbacks
                    for callback in self.callbacks:
                        try:
                            callback(analysis_data)
                        except Exception as e:
                            logger.error(f"Error in audio callback: {e}")
                    
                    # Control recording duration
                    if self.record_seconds > 0:
                        elapsed = time.time() - self.start_time
                        if elapsed >= self.record_seconds:
                            break
                            
                except Exception as e:
                    logger.error(f"Error in recording loop: {e}")
                    break
            
        except Exception as e:
            logger.error(f"Error in audio recording loop: {e}")
        finally:
            if self.stream:
                self.stream.stop_stream()
                self.stream.close()
                self.stream = None
        
        logger.info("Audio recording stopped")
    
    def start_recording(self, session_id: str = None, duration: int = 0) -> bool:
        """Start audio recording for 5 minutes (exam duration)"""
        if self.is_recording:
            logger.warning("Recording is already in progress")
            return False
        
        if self.audio is None:
            logger.error("Audio processor not initialized")
            return False
        
        try:
            # Initialize microphone if not already done
            if not self.initialize_microphone():
                return False
            
            # Set recording parameters - continuous recording if no duration specified
            self.record_seconds = duration if duration > 0 else self.default_exam_duration
            self.audio_data = []
            self.is_recording = True
            self.start_time = time.time()
            
            # Store session ID for filename generation and auto-save settings
            self._current_session_id = session_id
            self._auto_save_interval = 15  # Auto-save every 15 seconds (for 5-min test)
            self._last_auto_save = time.time()
            self._temp_audio_data = []  # Store audio chunks for auto-save
            
            # Start recording thread
            self.recording_thread = threading.Thread(target=self._recording_loop)
            self.recording_thread.daemon = True
            self.recording_thread.start()
            
            logger.info(f"Audio recording started for session: {session_id} (Duration: {self.record_seconds}s)")
            return True
            
        except Exception as e:
            logger.error(f"Error starting audio recording: {e}")
            return False
    
    def stop_recording(self, session_id: str = None) -> Optional[str]:
        """Stop audio recording and save to file"""
        if not self.is_recording:
            logger.warning("No recording in progress")
            return None
        
        try:
            # Stop recording
            self.is_recording = False
            
            # Wait for recording thread to finish
            if self.recording_thread is not None:
                self.recording_thread.join(timeout=5.0)
            
            # Save audio data to file
            if self.audio_data:
                filepath = self._save_audio_file(session_id)
                
                if filepath:
                    # Clean up temporary auto-save files
                    self._cleanup_temp_files(session_id)
                    
                    logger.info(f"Audio recording successfully saved to: {filepath}")
                    return filepath
                else:
                    logger.error("Failed to save audio recording")
                    return None
            else:
                logger.warning("No audio data to save")
                return None
                
        except Exception as e:
            logger.error(f"Error stopping audio recording: {e}")
            return None
    
    def _save_audio_file(self, session_id: str = None) -> str:
        """Save recorded audio data to a WAV file"""
        try:
            # Generate filename
            if session_id is None:
                session_id = datetime.now().strftime("%Y%m%d_%H%M%S")
            
            filename = f"exam_audio_{session_id}.wav"
            filepath = os.path.join(self.output_dir, filename)
            
            # Log the intended save path
            logger.info(f"Audio will be saved to: {filepath}")
            
            # Save as WAV file
            with wave.open(filepath, 'wb') as wf:
                wf.setnchannels(self.channels)
                wf.setsampwidth(self.audio.get_sample_size(self.format))
                wf.setframerate(self.rate)
                wf.writeframes(b''.join(self.audio_data))
            
            # Verify file was created and has content
            if os.path.exists(filepath):
                file_size = os.path.getsize(filepath)
                logger.info(f"Audio file saved successfully: {filepath} (Size: {file_size/1024:.2f} KB)")
                if file_size == 0:
                    logger.error("Warning: Audio file is empty!")
            else:
                logger.error(f"Audio file was not created: {filepath}")
            
            return filepath
            
        except Exception as e:
            logger.error(f"Error saving audio file: {e}")
            return ""
    
    def _cleanup_temp_files(self, session_id: str = None):
        """Clean up temporary auto-save files after final save"""
        try:
            if session_id is None:
                session_id = getattr(self, '_current_session_id', 'unknown')
            
            # Find and remove temporary files
            import glob
            temp_pattern = os.path.join(self.output_dir, f"temp_audio_{session_id}_*.wav")
            temp_files = glob.glob(temp_pattern)
            
            removed_count = 0
            for temp_file in temp_files:
                try:
                    os.remove(temp_file)
                    removed_count += 1
                    logger.debug(f"Removed temporary file: {temp_file}")
                except Exception as e:
                    logger.warning(f"Could not remove temporary file {temp_file}: {e}")
            
            if removed_count > 0:
                logger.info(f"Cleaned up {removed_count} temporary audio files for session {session_id}")
            
        except Exception as e:
            logger.error(f"Error cleaning up temporary files: {e}")
    
    def capture_audio_sample(self, duration: float = 1.0) -> Optional[np.ndarray]:
        """Capture a short audio sample for analysis"""
        if self.audio is None:
            logger.error("Audio processor not initialized")
            return None
        
        try:
            if not self.initialize_microphone():
                return None
            
            # Open stream
            stream = self.audio.open(
                format=self.format,
                channels=self.channels,
                rate=self.rate,
                input=True,
                frames_per_buffer=self.chunk_size
            )
            
            # Calculate number of chunks needed
            chunks_needed = int(self.rate / self.chunk_size * duration)
            audio_data = []
            
            # Record for specified duration
            for _ in range(chunks_needed):
                data = stream.read(self.chunk_size, exception_on_overflow=False)
                audio_data.append(data)
            
            # Close stream
            stream.stop_stream()
            stream.close()
            
            # Convert to numpy array
            audio_array = np.frombuffer(b''.join(audio_data), dtype=np.int16)
            return audio_array.astype(np.float32) / 32768.0
            
        except Exception as e:
            logger.error(f"Error capturing audio sample: {e}")
            return None
    
    def get_recording_status(self) -> Dict[str, Any]:
        """Get current recording status and statistics"""
        duration = 0
        if self.start_time:
            duration = time.time() - self.start_time
        
        return {
            'is_recording': self.is_recording,
            'duration': duration,
            'sample_rate': self.rate,
            'channels': self.channels,
            'chunk_size': self.chunk_size,
            'data_chunks': len(self.audio_data)
        }
    
    def cleanup(self):
        """Clean up resources"""
        try:
            # Stop recording if active
            if self.is_recording:
                self.stop_recording()
            
            # Close stream
            if self.stream is not None:
                self.stream.stop_stream()
                self.stream.close()
                self.stream = None
            
            # Terminate PyAudio
            if self.audio is not None:
                self.audio.terminate()
                self.audio = None
            
            logger.info("Audio processor cleaned up successfully")
            
        except Exception as e:
            logger.error(f"Error during cleanup: {e}")
    
    def __del__(self):
        """Destructor to ensure cleanup"""
        self.cleanup()

# Global audio processor instance
audio_processor = AudioProcessor()

def initialize_audio_monitoring(session_id: str = None) -> bool:
    """Initialize audio monitoring for an exam session (continuous recording)"""
    try:
        # Start continuous recording (duration=0 means record until stopped)
        if not audio_processor.start_recording(session_id, duration=0):
            return False
        
        logger.info(f"Audio monitoring initialized for session: {session_id} (continuous recording)")
        return True
        
    except Exception as e:
        logger.error(f"Error initializing audio monitoring: {e}")
        return False

def stop_audio_monitoring(session_id: str = None) -> Optional[str]:
    """Stop audio monitoring and return the recording filepath"""
    try:
        filepath = audio_processor.stop_recording(session_id)
        audio_processor.cleanup()
        logger.info("Audio monitoring stopped")
        return filepath
    except Exception as e:
        logger.error(f"Error stopping audio monitoring: {e}")
        return None

def get_audio_status() -> Dict[str, Any]:
    """Get current audio monitoring status"""
    return audio_processor.get_recording_status()

# Example callback function for audio analysis
def log_audio_analysis(analysis_data: Dict[str, Any]):
    """Example callback to log audio analysis data"""
    logger.info(f"Audio: Amplitude={analysis_data['amplitude']:.2f}, "
               f"Silent={analysis_data['is_silent']}, "
               f"Voice={analysis_data['is_voice']}, "
               f"Noise={analysis_data['is_noise']}")

if __name__ == "__main__":
    # Test the audio processor
    print("Testing Audio Processor...")
    
    # Add callback
    audio_processor.add_callback(log_audio_analysis)
    
    # Start recording
    if audio_processor.start_recording("test_session", duration=10):
        print("Recording started for 10 seconds...")
        
        try:
            # Record for 10 seconds
            time.sleep(10)
        except KeyboardInterrupt:
            pass
        
        # Stop recording
        filepath = audio_processor.stop_recording()
        print(f"Recording saved to: {filepath}")
    
    # Cleanup
    audio_processor.cleanup()
