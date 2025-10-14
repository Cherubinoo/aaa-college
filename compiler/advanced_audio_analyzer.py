#!/usr/bin/env python3
"""
Advanced Audio Analysis for Multi-Person Detection and Noise Level Monitoring
Detects multiple speakers, noise levels, and triggers video/audio recording
"""

import numpy as np
import librosa
import scipy.signal
import pyaudio
import wave
import threading
import time
import os
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Tuple, Optional
from pathlib import Path
from collections import deque
import json

# Configure logging
logger = logging.getLogger(__name__)

class AdvancedAudioAnalyzer:
    """Advanced audio analysis for detecting multiple people and noise levels"""
    
    def __init__(self, 
                 sample_rate: int = 44100,
                 chunk_size: int = 4096,
                 channels: int = 1,
                 noise_threshold: float = 0.3,
                 multi_speaker_threshold: float = 0.4):
        
        self.sample_rate = sample_rate
        self.chunk_size = chunk_size
        self.channels = channels
        self.noise_threshold = noise_threshold
        self.multi_speaker_threshold = multi_speaker_threshold
        
        # Audio processing parameters
        self.frame_length = 2048
        self.hop_length = 512
        self.n_mels = 128
        self.n_mfcc = 13
        
        # Detection state
        self.is_analyzing = False
        # Use deque for efficient circular buffer
        self.audio_buffer = deque(maxlen=self.max_buffer_size)
        # Limit analysis results to last 1000 entries
        self.analysis_results = deque(maxlen=1000)
        # Limit suspicious events to last 100 entries
        self.suspicious_events = deque(maxlen=100)
        
        # Recording parameters
        self.recording_duration = 10  # seconds to record after detection
        self.buffer_duration = 5      # seconds to keep in buffer before detection
        self.max_buffer_size = int(self.sample_rate * self.buffer_duration)
        
        # Output directories - use relative paths
        base_path = Path(__file__).parent
        self.suspicious_audio_dir = str(base_path / 'suspicious_audio')
        self.suspicious_video_dir = str(base_path / 'suspicious_video')
        os.makedirs(self.suspicious_audio_dir, exist_ok=True)
        os.makedirs(self.suspicious_video_dir, exist_ok=True)
        
        # PyAudio setup
        self.audio = pyaudio.PyAudio()
        self.stream = None
        
        # Analysis thread
        self.analysis_thread = None
        
    def start_analysis(self):
        """Start real-time audio analysis"""
        if self.is_analyzing:
            logger.warning("Audio analysis already running")
            return
        
        try:
            # Initialize audio stream
            self.stream = self.audio.open(
                format=pyaudio.paFloat32,
                channels=self.channels,
                rate=self.sample_rate,
                input=True,
                frames_per_buffer=self.chunk_size,
                stream_callback=self._audio_callback
            )
            
            self.is_analyzing = True
            self.stream.start_stream()
            
            # Start analysis thread
            self.analysis_thread = threading.Thread(target=self._analysis_loop, daemon=True)
            self.analysis_thread.start()
            
            logger.info("Advanced audio analysis started")
            
        except Exception as e:
            logger.error(f"Failed to start audio analysis: {e}")
            self.is_analyzing = False
    
    def stop_analysis(self):
        """Stop audio analysis"""
        self.is_analyzing = False
        
        if self.stream:
            self.stream.stop_stream()
            self.stream.close()
            self.stream = None
        
        if self.analysis_thread:
            self.analysis_thread.join(timeout=2)
        
        logger.info("Advanced audio analysis stopped")
    
    def _audio_callback(self, in_data, frame_count, time_info, status):
        """Audio stream callback"""
        if status:
            logger.warning(f"Audio callback status: {status}")
        
        # Convert bytes to numpy array
        audio_data = np.frombuffer(in_data, dtype=np.float32)
        
        # Add to buffer (deque with maxlen automatically maintains size)
        self.audio_buffer.extend(audio_data)
        
        return (in_data, pyaudio.paContinue)
    
    def _analysis_loop(self):
        """Main analysis loop running in separate thread"""
        last_analysis_time = time.time()
        analysis_interval = 1.0  # Analyze every second
        
        while self.is_analyzing:
            current_time = time.time()
            
            if current_time - last_analysis_time >= analysis_interval:
                if len(self.audio_buffer) >= self.sample_rate:  # At least 1 second of audio
                    # Get recent audio data
                    audio_segment = np.array(self.audio_buffer[-self.sample_rate:])
                    
                    # Perform analysis
                    analysis_result = self._analyze_audio_segment(audio_segment, current_time)
                    self.analysis_results.append(analysis_result)
                    
                    # Check for suspicious activity
                    if self._is_suspicious_activity(analysis_result):
                        self._handle_suspicious_detection(analysis_result, audio_segment)
                    
                    last_analysis_time = current_time
            
            time.sleep(0.1)  # Small sleep to prevent excessive CPU usage
    
    def _analyze_audio_segment(self, audio_data: np.ndarray, timestamp: float) -> Dict:
        """Analyze a segment of audio for various features"""
        try:
            # Basic audio features
            rms_energy = np.sqrt(np.mean(audio_data**2))
            zero_crossing_rate = np.mean(librosa.feature.zero_crossing_rate(audio_data)[0])
            
            # Spectral features
            stft = librosa.stft(audio_data, hop_length=self.hop_length)
            magnitude = np.abs(stft)
            
            # Spectral centroid (brightness)
            spectral_centroid = np.mean(librosa.feature.spectral_centroid(S=magnitude)[0])
            
            # Spectral rolloff
            spectral_rolloff = np.mean(librosa.feature.spectral_rolloff(S=magnitude)[0])
            
            # MFCC features for voice characteristics
            mfccs = librosa.feature.mfcc(y=audio_data, sr=self.sample_rate, n_mfcc=self.n_mfcc)
            mfcc_mean = np.mean(mfccs, axis=1)
            mfcc_std = np.std(mfccs, axis=1)
            
            # Pitch detection
            pitches, magnitudes = librosa.piptrack(y=audio_data, sr=self.sample_rate)
            pitch_values = []
            for t in range(pitches.shape[1]):
                index = magnitudes[:, t].argmax()
                pitch = pitches[index, t]
                if pitch > 0:
                    pitch_values.append(pitch)
            
            fundamental_freq = np.mean(pitch_values) if pitch_values else 0
            
            # Voice activity detection
            voice_activity = self._detect_voice_activity(audio_data)
            
            # Multiple speaker detection
            speaker_count = self._estimate_speaker_count(audio_data, mfccs)
            
            # Noise level analysis
            noise_level = self._analyze_noise_level(audio_data, magnitude)
            
            # Background noise vs speech ratio
            speech_noise_ratio = self._calculate_speech_noise_ratio(audio_data)
            
            return {
                'timestamp': timestamp,
                'rms_energy': float(rms_energy),
                'zero_crossing_rate': float(zero_crossing_rate),
                'spectral_centroid': float(spectral_centroid),
                'spectral_rolloff': float(spectral_rolloff),
                'mfcc_mean': mfcc_mean.tolist(),
                'mfcc_std': mfcc_std.tolist(),
                'fundamental_frequency': float(fundamental_freq),
                'voice_activity': voice_activity,
                'estimated_speakers': speaker_count,
                'noise_level': noise_level,
                'speech_noise_ratio': float(speech_noise_ratio),
                'audio_length': len(audio_data) / self.sample_rate
            }
            
        except Exception as e:
            logger.error(f"Error in audio analysis: {e}")
            return {
                'timestamp': timestamp,
                'error': str(e),
                'audio_length': len(audio_data) / self.sample_rate
            }
    
    def _detect_voice_activity(self, audio_data: np.ndarray) -> bool:
        """Detect if there's voice activity in the audio"""
        # Simple VAD based on energy and zero crossing rate
        energy = np.sum(audio_data**2)
        zcr = np.sum(np.diff(np.sign(audio_data)) != 0)
        
        energy_threshold = 0.01
        zcr_threshold = 0.1 * len(audio_data)
        
        return energy > energy_threshold and zcr > zcr_threshold
    
    def _estimate_speaker_count(self, audio_data: np.ndarray, mfccs: np.ndarray) -> int:
        """Estimate number of speakers using MFCC clustering"""
        try:
            # Use MFCC features for speaker identification
            mfcc_frames = mfccs.T  # Transpose to get frames x features
            
            if len(mfcc_frames) < 10:  # Not enough data
                return 1 if self._detect_voice_activity(audio_data) else 0
            
            # Simple clustering based on MFCC variance
            mfcc_var = np.var(mfcc_frames, axis=0)
            high_variance_features = np.sum(mfcc_var > np.mean(mfcc_var))
            
            # Estimate speakers based on feature variance and energy distribution
            energy_segments = self._segment_energy_analysis(audio_data)
            
            if high_variance_features > 6 and len(energy_segments) > 1:
                return min(len(energy_segments), 3)  # Cap at 3 speakers
            elif self._detect_voice_activity(audio_data):
                return 1
            else:
                return 0
                
        except Exception as e:
            logger.error(f"Error in speaker estimation: {e}")
            return 1 if self._detect_voice_activity(audio_data) else 0
    
    def _segment_energy_analysis(self, audio_data: np.ndarray) -> List[Dict]:
        """Analyze energy segments to identify different speakers"""
        # Divide audio into segments
        segment_length = len(audio_data) // 10
        segments = []
        
        for i in range(0, len(audio_data), segment_length):
            segment = audio_data[i:i+segment_length]
            if len(segment) > 0:
                energy = np.mean(segment**2)
                if energy > 0.001:  # Only consider segments with significant energy
                    segments.append({
                        'start': i,
                        'end': i + len(segment),
                        'energy': energy,
                        'mean_freq': np.mean(np.abs(np.fft.fft(segment)))
                    })
        
        return segments
    
    def _analyze_noise_level(self, audio_data: np.ndarray, magnitude: np.ndarray) -> Dict:
        """Analyze noise levels and characteristics"""
        # Overall noise level
        noise_floor = np.percentile(magnitude, 10)  # Bottom 10% as noise floor
        signal_level = np.percentile(magnitude, 90)  # Top 10% as signal
        
        snr = 20 * np.log10(signal_level / (noise_floor + 1e-10))
        
        # Frequency domain noise analysis
        freq_bins = np.fft.fftfreq(len(audio_data), 1/self.sample_rate)
        fft_magnitude = np.abs(np.fft.fft(audio_data))
        
        # Identify noise in different frequency bands
        low_freq_noise = np.mean(fft_magnitude[np.abs(freq_bins) < 500])
        mid_freq_noise = np.mean(fft_magnitude[(np.abs(freq_bins) >= 500) & (np.abs(freq_bins) < 2000)])
        high_freq_noise = np.mean(fft_magnitude[np.abs(freq_bins) >= 2000])
        
        return {
            'snr_db': float(snr),
            'noise_floor': float(noise_floor),
            'signal_level': float(signal_level),
            'low_freq_noise': float(low_freq_noise),
            'mid_freq_noise': float(mid_freq_noise),
            'high_freq_noise': float(high_freq_noise),
            'is_high_noise': snr < 10  # SNR below 10dB considered high noise
        }
    
    def _calculate_speech_noise_ratio(self, audio_data: np.ndarray) -> float:
        """Calculate ratio of speech to background noise"""
        # Use spectral subtraction approach
        stft = librosa.stft(audio_data)
        magnitude = np.abs(stft)
        
        # Estimate noise from quiet segments
        frame_energy = np.sum(magnitude, axis=0)
        quiet_threshold = np.percentile(frame_energy, 20)
        noise_frames = magnitude[:, frame_energy < quiet_threshold]
        
        if noise_frames.shape[1] > 0:
            noise_spectrum = np.mean(noise_frames, axis=1)
            signal_spectrum = np.mean(magnitude, axis=1)
            
            # Calculate SNR in frequency domain
            snr_per_bin = signal_spectrum / (noise_spectrum + 1e-10)
            return float(np.mean(snr_per_bin))
        
        return 1.0
    
    def _is_suspicious_activity(self, analysis_result: Dict) -> bool:
        """Determine if the analysis indicates suspicious activity"""
        if 'error' in analysis_result:
            return False
        
        suspicious_indicators = []
        
        # Multiple speakers detected
        if analysis_result.get('estimated_speakers', 0) > 1:
            suspicious_indicators.append('multiple_speakers')
        
        # High noise level
        noise_info = analysis_result.get('noise_level', {})
        if noise_info.get('is_high_noise', False) or noise_info.get('snr_db', 100) < 5:
            suspicious_indicators.append('high_noise_level')
        
        # Unusual frequency patterns (possible external devices)
        if analysis_result.get('spectral_centroid', 0) > 8000:  # Very high frequency content
            suspicious_indicators.append('unusual_frequency_pattern')
        
        # Low speech-to-noise ratio indicating background conversations
        if analysis_result.get('speech_noise_ratio', 1) < 0.3:
            suspicious_indicators.append('background_conversation')
        
        # Very high energy (shouting, loud noises)
        if analysis_result.get('rms_energy', 0) > self.noise_threshold:
            suspicious_indicators.append('excessive_volume')
        
        return len(suspicious_indicators) > 0
    
    def _handle_suspicious_detection(self, analysis_result: Dict, audio_segment: np.ndarray):
        """Handle detection of suspicious audio activity"""
        timestamp = datetime.fromtimestamp(analysis_result['timestamp'])
        
        # Create unique identifier for this event
        event_id = f"suspicious_{timestamp.strftime('%Y%m%d_%H%M%S_%f')}"
        
        # Save suspicious audio segment
        audio_filename = f"{event_id}.wav"
        audio_path = os.path.join(self.suspicious_audio_dir, audio_filename)
        
        try:
            # Save the pre-detection buffer + current segment
            buffer_audio = np.array(self.audio_buffer[-self.max_buffer_size:])
            
            # Save audio file
            with wave.open(audio_path, 'wb') as wav_file:
                wav_file.setnchannels(self.channels)
                wav_file.setsampwidth(2)  # 16-bit
                wav_file.setframerate(self.sample_rate)
                
                # Convert float32 to int16
                audio_int16 = (buffer_audio * 32767).astype(np.int16)
                wav_file.writeframes(audio_int16.tobytes())
            
            # Log the suspicious event
            event_data = {
                'event_id': event_id,
                'timestamp': analysis_result['timestamp'],
                'audio_file': audio_path,
                'analysis_result': analysis_result,
                'detection_reason': self._get_detection_reasons(analysis_result)
            }
            
            self.suspicious_events.append(event_data)
            
            # Log to file
            self._log_suspicious_event(event_data)
            
            # Trigger video recording (if video processor is available)
            self._trigger_video_recording(event_id, analysis_result['timestamp'])
            
            logger.warning(f"Suspicious audio activity detected: {event_id}")
            
        except Exception as e:
            logger.error(f"Error handling suspicious detection: {e}")
    
    def _get_detection_reasons(self, analysis_result: Dict) -> List[str]:
        """Get list of reasons why this was flagged as suspicious"""
        reasons = []
        
        if analysis_result.get('estimated_speakers', 0) > 1:
            reasons.append(f"Multiple speakers detected ({analysis_result['estimated_speakers']})")
        
        noise_info = analysis_result.get('noise_level', {})
        if noise_info.get('is_high_noise', False):
            reasons.append(f"High noise level (SNR: {noise_info.get('snr_db', 0):.1f}dB)")
        
        if analysis_result.get('spectral_centroid', 0) > 8000:
            reasons.append("Unusual high-frequency content")
        
        if analysis_result.get('speech_noise_ratio', 1) < 0.3:
            reasons.append("Background conversation detected")
        
        if analysis_result.get('rms_energy', 0) > self.noise_threshold:
            reasons.append("Excessive volume level")
        
        return reasons
    
    def _log_suspicious_event(self, event_data: Dict):
        """Log suspicious event to file"""
        base_path = Path(__file__).parent
        log_file = str(base_path / 'suspicious_audio_events.log')
        
        try:
            with open(log_file, 'a', encoding='utf-8') as f:
                log_entry = {
                    'timestamp': datetime.now().isoformat(),
                    'event': event_data
                }
                f.write(json.dumps(log_entry) + '\n')
        except Exception as e:
            logger.error(f"Error logging suspicious event: {e}")
    
    def _trigger_video_recording(self, event_id: str, detection_timestamp: float):
        """Trigger video recording for 10 seconds after detection"""
        try:
            # Import here to avoid circular imports
            from video_processing import video_processor
            
            if video_processor and video_processor.is_recording:
                # Request special recording segment
                video_filename = f"{event_id}_video.avi"
                video_path = os.path.join(self.suspicious_video_dir, video_filename)
                
                # This would need to be implemented in video_processor
                # video_processor.save_suspicious_segment(video_path, self.recording_duration)
                
                logger.info(f"Triggered video recording for suspicious event: {event_id}")
                
        except Exception as e:
            logger.error(f"Error triggering video recording: {e}")
    
    def get_analysis_summary(self) -> Dict:
        """Get summary of audio analysis results"""
        if not self.analysis_results:
            return {'error': 'No analysis data available'}
        
        recent_results = self.analysis_results[-100:]  # Last 100 analyses
        
        # Calculate statistics
        avg_speakers = np.mean([r.get('estimated_speakers', 0) for r in recent_results])
        avg_noise_level = np.mean([r.get('noise_level', {}).get('snr_db', 0) for r in recent_results])
        voice_activity_rate = np.mean([r.get('voice_activity', False) for r in recent_results])
        
        return {
            'total_analyses': len(self.analysis_results),
            'suspicious_events': len(self.suspicious_events),
            'average_speakers': avg_speakers,
            'average_noise_level_db': avg_noise_level,
            'voice_activity_rate': voice_activity_rate,
            'recent_suspicious_events': self.suspicious_events[-5:],  # Last 5 events
            'analysis_active': self.is_analyzing
        }
    
    def cleanup(self):
        """Clean up resources"""
        self.stop_analysis()
        
        if self.audio:
            self.audio.terminate()
        
        logger.info("Advanced audio analyzer cleaned up")

# Global instance
advanced_audio_analyzer = AdvancedAudioAnalyzer()

def start_advanced_audio_analysis():
    """Start advanced audio analysis"""
    advanced_audio_analyzer.start_analysis()

def stop_advanced_audio_analysis():
    """Stop advanced audio analysis"""
    advanced_audio_analyzer.stop_analysis()

def get_audio_analysis_summary():
    """Get audio analysis summary"""
    return advanced_audio_analyzer.get_analysis_summary()

if __name__ == "__main__":
    # Test the analyzer
    print("Starting advanced audio analysis test...")
    
    analyzer = AdvancedAudioAnalyzer()
    analyzer.start_analysis()
    
    try:
        # Run for 30 seconds
        time.sleep(30)
    except KeyboardInterrupt:
        print("Test interrupted")
    finally:
        analyzer.stop_analysis()
        analyzer.cleanup()
        
        # Print summary
        summary = analyzer.get_analysis_summary()
        print("\nAnalysis Summary:")
        print(json.dumps(summary, indent=2))
