# Recording Directories Documentation

## Overview
The application creates and uses several directories for storing exam recordings. These directories are automatically created when the application starts and are intentionally excluded from version control for privacy.

## Directory Structure

### 📁 `audio_recordings/`
- **Purpose**: Stores audio recordings from exam sessions
- **File Format**: `.wav` files
- **Naming Convention**: `exam_audio_[session_id].wav`
- **Auto-save**: Temporary files saved as `temp_audio_[session_id]_[timestamp].wav`

### 📁 `recordings/`
- **Purpose**: Stores video recordings from exam sessions
- **File Format**: `.avi` files
- **Naming Convention**: `exam_recording_[session_id].avi`
- **Settings**: 15 FPS, 640x480 resolution, XVID codec

### 📁 `suspicious_audio/`
- **Purpose**: Stores audio segments flagged as suspicious
- **Created When**: Anti-cheating system detects potential violations in audio
- **Used By**: `advanced_audio_analyzer.py`

### 📁 `suspicious_video/`
- **Purpose**: Stores video segments flagged as suspicious  
- **Created When**: Google Face Mesh detects extreme head turns
- **Used By**: `face_mesh_detector.py`

## Why These Directories Are Empty

1. **Fresh Installation**: No recordings have been made yet
2. **Privacy Protection**: These directories are in `.gitignore` to prevent accidental commits
3. **Automatic Creation**: Directories are created on app startup, ready for use

## How Recordings Are Generated

### To Generate Audio Recordings:
1. Start the Flask application: `python app.py`
2. Login as a candidate
3. Start an exam session
4. Audio monitoring will automatically begin
5. Recording saved when exam ends or monitoring stops

### To Generate Video Recordings:
1. Start the Flask application: `python app.py`
2. Login as a candidate  
3. Start an exam session with webcam enabled
4. Video monitoring will automatically begin
5. Recording saved when exam ends or monitoring stops

## Storage Management

### File Retention
- Recordings are stored locally only
- No automatic deletion (manual cleanup required)
- Consider implementing a retention policy for production

### Disk Space Estimates
- **Audio**: ~10 MB per hour (WAV format)
- **Video**: ~100-200 MB per hour (AVI format)

## Security Notes

⚠️ **Important**: 
- These directories contain sensitive exam data
- Never commit recordings to version control
- Implement proper access controls in production
- Consider encryption for stored recordings
- Follow data protection regulations (GDPR, FERPA, etc.)

## Troubleshooting

If recordings are not being saved:

1. **Check Permissions**: Ensure the application has write access
2. **Check Disk Space**: Ensure sufficient storage available
3. **Check Logs**: Review application logs for errors
4. **Verify Camera/Microphone**: Ensure devices are accessible
5. **Browser Permissions**: Grant camera/microphone access when prompted

## Testing Recording Functionality

To test if recording works:

```bash
# Start the application
python app.py

# Navigate to http://localhost:5000
# Login with candidate credentials (username: cand, password: cand123)
# Start an exam and allow camera/microphone access
# Complete or stop the exam
# Check the respective directories for saved files
```
