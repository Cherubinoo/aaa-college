"""
Convert all existing AVI video recordings to MP4 format
"""
import cv2
import os
from pathlib import Path

def convert_avi_to_mp4(avi_path, mp4_path):
    """Convert a single AVI file to MP4"""
    try:
        # Open the AVI file
        cap = cv2.VideoCapture(avi_path)
        
        if not cap.isOpened():
            print(f"❌ Could not open {avi_path}")
            return False
        
        # Get video properties
        fps = int(cap.get(cv2.CAP_PROP_FPS))
        if fps == 0:
            fps = 20  # Default fallback
        
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        
        print(f"Converting: {os.path.basename(avi_path)}")
        print(f"  Resolution: {width}x{height}, FPS: {fps}, Frames: {total_frames}")
        
        # Create MP4 writer with mp4v codec
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        out = cv2.VideoWriter(mp4_path, fourcc, fps, (width, height))
        
        if not out.isOpened():
            print(f"❌ Could not create MP4 writer for {mp4_path}")
            cap.release()
            return False
        
        # Copy frames
        frame_count = 0
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            out.write(frame)
            frame_count += 1
            
            # Progress indicator
            if frame_count % 100 == 0:
                progress = (frame_count / total_frames * 100) if total_frames > 0 else 0
                print(f"  Progress: {frame_count}/{total_frames} ({progress:.1f}%)", end='\r')
        
        # Clean up
        cap.release()
        out.release()
        
        # Verify the MP4 file was created
        if os.path.exists(mp4_path):
            mp4_size = os.path.getsize(mp4_path)
            avi_size = os.path.getsize(avi_path)
            print(f"\n✅ Converted successfully!")
            print(f"  AVI: {avi_size/1024:.1f} KB → MP4: {mp4_size/1024:.1f} KB")
            return True
        else:
            print(f"\n❌ MP4 file was not created")
            return False
            
    except Exception as e:
        print(f"❌ Error converting {avi_path}: {e}")
        return False

def main():
    """Find and convert all AVI files in the recordings directory"""
    recordings_dir = Path(__file__).parent / 'compiler' / 'recordings'
    
    if not recordings_dir.exists():
        print(f"❌ Recordings directory not found: {recordings_dir}")
        return
    
    print("="*60)
    print("VIDEO CONVERTER: AVI → MP4")
    print("="*60)
    print(f"Scanning: {recordings_dir}\n")
    
    # Find all AVI files
    avi_files = list(recordings_dir.glob('*.avi'))
    
    if not avi_files:
        print("No AVI files found to convert.")
        return
    
    print(f"Found {len(avi_files)} AVI file(s) to convert:\n")
    
    converted = 0
    failed = 0
    
    for avi_file in avi_files:
        # Create MP4 filename
        mp4_file = avi_file.with_suffix('.mp4')
        
        # Check if MP4 already exists
        if mp4_file.exists():
            print(f"⚠️  Skipping {avi_file.name} - MP4 already exists")
            continue
        
        # Convert
        success = convert_avi_to_mp4(str(avi_file), str(mp4_file))
        
        if success:
            converted += 1
            # Optionally delete the AVI file after successful conversion
            # Uncomment the next lines if you want to delete AVI files
            # os.remove(str(avi_file))
            # print(f"  Deleted original AVI file")
        else:
            failed += 1
        
        print()  # Blank line between files
    
    print("="*60)
    print("CONVERSION COMPLETE")
    print("="*60)
    print(f"✅ Converted: {converted}")
    print(f"❌ Failed: {failed}")
    print(f"Total: {len(avi_files)}")
    print()
    print("Note: Original AVI files are kept. Delete them manually if needed.")

if __name__ == '__main__':
    main()
