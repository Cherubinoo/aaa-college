#!/usr/bin/env python3
"""
Test script for Advanced Audio Analysis
"""

import sys
import time
import numpy as np

# Add compiler directory to path
sys.path.append('compiler')

def test_audio_analyzer():
    """Test the advanced audio analyzer"""
    print("🎤 Testing Advanced Audio Analyzer...")
    
    try:
        from compiler.advanced_audio_analyzer import AdvancedAudioAnalyzer
        
        # Create analyzer instance
        analyzer = AdvancedAudioAnalyzer(
            sample_rate=22050,  # Lower sample rate for testing
            chunk_size=1024,
            noise_threshold=0.2
        )
        
        print("✅ Audio analyzer created successfully")
        
        # Test audio analysis without actual recording
        print("\n🧪 Testing audio analysis functions...")
        
        # Create test audio data
        duration = 2  # seconds
        sample_rate = 22050
        t = np.linspace(0, duration, int(sample_rate * duration))
        
        # Generate test audio with multiple frequencies (simulating speech)
        test_audio = (
            0.3 * np.sin(2 * np.pi * 440 * t) +  # A4 note
            0.2 * np.sin(2 * np.pi * 880 * t) +  # A5 note
            0.1 * np.random.normal(0, 0.1, len(t))  # Background noise
        ).astype(np.float32)
        
        # Analyze the test audio
        analysis_result = analyzer._analyze_audio_segment(test_audio, time.time())
        
        print("✅ Audio analysis completed")
        print(f"   - RMS Energy: {analysis_result.get('rms_energy', 0):.4f}")
        print(f"   - Estimated Speakers: {analysis_result.get('estimated_speakers', 0)}")
        print(f"   - Voice Activity: {analysis_result.get('voice_activity', False)}")
        print(f"   - Noise Level SNR: {analysis_result.get('noise_level', {}).get('snr_db', 0):.2f}dB")
        
        # Test suspicious activity detection
        is_suspicious = analyzer._is_suspicious_activity(analysis_result)
        print(f"   - Suspicious Activity: {is_suspicious}")
        
        # Test with high noise audio
        print("\n🔊 Testing with high noise audio...")
        high_noise_audio = np.random.normal(0, 0.5, len(t)).astype(np.float32)
        noise_analysis = analyzer._analyze_audio_segment(high_noise_audio, time.time())
        
        is_noise_suspicious = analyzer._is_suspicious_activity(noise_analysis)
        print(f"   - High Noise Suspicious: {is_noise_suspicious}")
        print(f"   - Noise SNR: {noise_analysis.get('noise_level', {}).get('snr_db', 0):.2f}dB")
        
        # Test summary generation
        print("\n📊 Testing analysis summary...")
        analyzer.analysis_results = [analysis_result, noise_analysis]
        summary = analyzer.get_analysis_summary()
        
        print("✅ Summary generated:")
        print(f"   - Total Analyses: {summary.get('total_analyses', 0)}")
        print(f"   - Suspicious Events: {summary.get('suspicious_events', 0)}")
        print(f"   - Average Speakers: {summary.get('average_speakers', 0):.2f}")
        
        # Cleanup
        analyzer.cleanup()
        print("\n✅ Audio analyzer test completed successfully!")
        return True
        
    except ImportError as e:
        print(f"❌ Import error: {e}")
        print("Make sure all required packages are installed:")
        print("   pip install librosa pyaudio numpy scipy")
        return False
        
    except Exception as e:
        print(f"❌ Test failed: {e}")
        return False

def test_directories():
    """Test that required directories exist"""
    print("\n📁 Testing directory structure...")
    
    import os
    
    directories = [
        "compiler/suspicious_audio",
        "compiler/suspicious_video"
    ]
    
    for directory in directories:
        if os.path.exists(directory):
            print(f"✅ {directory} exists")
        else:
            print(f"❌ {directory} missing")
            try:
                os.makedirs(directory, exist_ok=True)
                print(f"✅ Created {directory}")
            except Exception as e:
                print(f"❌ Failed to create {directory}: {e}")
                return False
    
    return True

def main():
    """Run all tests"""
    print("🚀 Advanced Audio Analysis Test Suite")
    print("=" * 50)
    
    tests = [
        ("Directory Structure", test_directories),
        ("Audio Analyzer", test_audio_analyzer)
    ]
    
    passed = 0
    for test_name, test_func in tests:
        print(f"\n🧪 Running {test_name} test...")
        try:
            if test_func():
                print(f"✅ {test_name} test PASSED")
                passed += 1
            else:
                print(f"❌ {test_name} test FAILED")
        except Exception as e:
            print(f"💥 {test_name} test CRASHED: {e}")
    
    print("\n" + "=" * 50)
    print(f"🏁 Test Results: {passed}/{len(tests)} tests passed")
    
    if passed == len(tests):
        print("🎉 All tests passed! Advanced audio analysis is ready.")
        print("\n📋 Next steps:")
        print("1. Start the exam system: python app.py")
        print("2. Login as candidate to test audio analysis")
        print("3. Check browser console for audio analysis logs")
    else:
        print("⚠️  Some tests failed. Check the errors above.")
    
    return passed == len(tests)

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
