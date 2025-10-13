import cv2
import torch
import numpy as np
from pathlib import Path
import sys

# Set UTF-8 encoding for Windows
if sys.platform.startswith('win'):
    import codecs
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.detach())
    sys.stderr = codecs.getwriter('utf-8')(sys.stderr.detach())

def process_video_with_model(model_path, input_video_path, output_video_path):
    """
    Process a video using a PyTorch model and save the output
    
    Args:
        model_path (str): Path to the .pt model file
        input_video_path (str): Path to the input video
        output_video_path (str): Path to save the processed video
    """
    try:
        # Load the model (YOLO model from Ultralytics)
        print(f"Loading model from {model_path}...")
        
        # Try to load as YOLO model first
        try:
            from ultralytics import YOLO
            model = YOLO(model_path)
            print("Model loaded as YOLO model successfully!")
            is_yolo = True
        except ImportError:
            print("Ultralytics not available, trying torch.load...")
            # Load with weights_only=False for compatibility
            model = torch.load(model_path, map_location='cpu', weights_only=False)
            
            # If the model is wrapped in a dict, extract the actual model
            if isinstance(model, dict):
                if 'model' in model:
                    model = model['model']
                elif 'state_dict' in model:
                    print("Warning: Model contains state_dict. You may need to define the model architecture first.")
                    model = model['state_dict']
            
            model.eval()
            print("Model loaded successfully!")
            is_yolo = False
        
        # Open input video
        print(f"Opening input video: {input_video_path}")
        cap = cv2.VideoCapture(input_video_path)
        
        if not cap.isOpened():
            raise ValueError(f"Could not open video file: {input_video_path}")
        
        # Get video properties
        fps = int(cap.get(cv2.CAP_PROP_FPS))
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        
        print(f"Video properties: {width}x{height}, {fps} FPS, {total_frames} frames")
        
        # Setup video writer
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        out = cv2.VideoWriter(output_video_path, fourcc, fps, (width, height))
        
        frame_count = 0
        
        print("Processing video frames...")
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            # Convert BGR to RGB for model processing
            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            
            # Convert to tensor and normalize if needed
            frame_tensor = torch.from_numpy(frame_rgb).float()
            frame_tensor = frame_tensor.permute(2, 0, 1)  # HWC to CHW
            frame_tensor = frame_tensor.unsqueeze(0)  # Add batch dimension
            frame_tensor = frame_tensor / 255.0  # Normalize to [0, 1]
            
            # Process with model
            with torch.no_grad():
                try:
                    if is_yolo:
                        # YOLO model processing
                        results = model(frame_rgb)
                        # Get the first result
                        result = results[0]
                        
                        # Draw bounding boxes and labels on the frame
                        output_frame = frame.copy()
                        
                        # Extract boxes, confidences, and class IDs
                        if result.boxes is not None:
                            boxes = result.boxes.xyxy.cpu().numpy()  # x1, y1, x2, y2
                            confidences = result.boxes.conf.cpu().numpy()
                            class_ids = result.boxes.cls.cpu().numpy()
                            
                            # Draw each detection
                            for i, (box, conf, cls_id) in enumerate(zip(boxes, confidences, class_ids)):
                                if conf > 0.5:  # Confidence threshold
                                    x1, y1, x2, y2 = map(int, box)
                                    
                                    # Draw bounding box
                                    cv2.rectangle(output_frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
                                    
                                    # Draw label
                                    label = f"{model.names[int(cls_id)]}: {conf:.2f}"
                                    cv2.putText(output_frame, label, (x1, y1 - 10), 
                                              cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)
                    else:
                        # Generic PyTorch model processing
                        if hasattr(model, 'forward'):
                            output = model(frame_tensor)
                        else:
                            print("Warning: Model doesn't have forward method. Skipping frame processing.")
                            output = frame_tensor
                        
                        # Convert output back to numpy
                        if isinstance(output, torch.Tensor):
                            output_np = output.squeeze(0).permute(1, 2, 0).cpu().numpy()
                            output_np = np.clip(output_np * 255, 0, 255).astype(np.uint8)
                            output_frame = cv2.cvtColor(output_np, cv2.COLOR_RGB2BGR)
                        else:
                            output_frame = frame
                        
                except Exception as e:
                    print(f"Error processing frame {frame_count}: {e}")
                    output_frame = frame
            
            # Write frame to output video
            out.write(output_frame)
            
            frame_count += 1
            if frame_count % 30 == 0:  # Print progress every 30 frames
                progress = (frame_count / total_frames) * 100
                print(f"Progress: {progress:.1f}% ({frame_count}/{total_frames} frames)")
        
        # Cleanup
        cap.release()
        out.release()
        cv2.destroyAllWindows()
        
        print(f"Video processing completed! Output saved to: {output_video_path}")
        print(f"Processed {frame_count} frames")
        
    except Exception as e:
        print(f"Error during video processing: {e}")
        return False
    
    return True

def process_webcam_with_model(model_path, output_video_path):
    """
    Process webcam feed using a PyTorch model and save the output

    Args:
        model_path (str): Path to the .pt model file
        output_video_path (str): Path to save the processed video
    """
    try:
        # Load the model (YOLO model from Ultralytics)
        print(f"Loading model from {model_path}...")

        # Try to load as YOLO model first
        try:
            from ultralytics import YOLO
            model = YOLO(model_path)
            print("Model loaded as YOLO model successfully!")
            is_yolo = True
        except ImportError:
            print("Ultralytics not available, trying torch.load...")
            model = torch.load(model_path, map_location='cpu', weights_only=False)

            if isinstance(model, dict):
                if 'model' in model:
                    model = model['model']
                elif 'state_dict' in model:
                    print("Warning: Model contains state_dict. You may need to define the model architecture first.")
                    model = model['state_dict']

            model.eval()
            print("Model loaded successfully!")
            is_yolo = False

        # Open webcam
        print("Opening webcam...")
        cap = cv2.VideoCapture(0)

        if not cap.isOpened():
            raise ValueError("Could not open webcam")

        # Get webcam properties
        fps = int(cap.get(cv2.CAP_PROP_FPS))
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

        print(f"Webcam properties: {width}x{height}, {fps} FPS")

        # Setup video writer
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        out = cv2.VideoWriter(output_video_path, fourcc, fps, (width, height))

        print("Processing webcam feed...")
        while True:
            ret, frame = cap.read()
            if not ret:
                print("Failed to grab frame. Exiting...")
                break

            # Convert BGR to RGB for model processing
            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

            # Convert to tensor and normalize if needed
            frame_tensor = torch.from_numpy(frame_rgb).float()
            frame_tensor = frame_tensor.permute(2, 0, 1)  # HWC to CHW
            frame_tensor = frame_tensor.unsqueeze(0)  # Add batch dimension
            frame_tensor = frame_tensor / 255.0  # Normalize to [0, 1]

            # Process with model
            with torch.no_grad():
                try:
                    if is_yolo:
                        results = model(frame_rgb)
                        result = results[0]

                        output_frame = frame.copy()

                        if result.boxes is not None:
                            boxes = result.boxes.xyxy.cpu().numpy()
                            confidences = result.boxes.conf.cpu().numpy()
                            class_ids = result.boxes.cls.cpu().numpy()

                            for i, (box, conf, cls_id) in enumerate(zip(boxes, confidences, class_ids)):
                                if conf > 0.5:
                                    x1, y1, x2, y2 = map(int, box)
                                    cv2.rectangle(output_frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
                                    label = f"{model.names[int(cls_id)]}: {conf:.2f}"
                                    cv2.putText(output_frame, label, (x1, y1 - 10), 
                                                cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)
                    else:
                        if hasattr(model, 'forward'):
                            output = model(frame_tensor)
                        else:
                            print("Warning: Model doesn't have forward method. Skipping frame processing.")
                            output = frame_tensor

                        if isinstance(output, torch.Tensor):
                            output_np = output.squeeze(0).permute(1, 2, 0).cpu().numpy()
                            output_np = np.clip(output_np * 255, 0, 255).astype(np.uint8)
                            output_frame = cv2.cvtColor(output_np, cv2.COLOR_RGB2BGR)
                        else:
                            output_frame = frame

                except Exception as e:
                    print(f"Error processing frame: {e}")
                    output_frame = frame

            # Display the frame
            cv2.imshow('Webcam Feed', output_frame)

            # Write frame to output video
            out.write(output_frame)

            if cv2.waitKey(1) & 0xFF == ord('q'):
                print("Exiting webcam feed...")
                break

        # Cleanup
        cap.release()
        out.release()
        cv2.destroyAllWindows()

        print(f"Webcam processing completed! Output saved to: {output_video_path}")

    except Exception as e:
        print(f"Error during webcam processing: {e}")
        return False

    return True

def login():
    """
    Simple login function for developers and candidates.
    Returns:
        str: Role of the logged-in user ('developer' or 'candidate').
    """
    print("Please log in to continue.")
    
    # Predefined credentials for demonstration
    credentials = {
        "developer": {"username": "dev", "password": "dev123"},
        "candidate": {"username": "cand", "password": "cand123"}
    }

    while True:
        role = input("Enter your role (developer/candidate): ").strip().lower()
        if role not in credentials:
            print("Invalid role. Please enter 'developer' or 'candidate'.")
            continue

        username = input("Username: ").strip()
        password = input("Password: ").strip()

        if username == credentials[role]["username"] and password == credentials[role]["password"]:
            print(f"Login successful! Welcome, {role}.")
            return role
        else:
            print("Invalid credentials. Please try again.")

def main():
    user_role = login()

    model_path = "best.pt"
    output_video = "webcam_output.mp4"

    if not Path(model_path).exists():
        print(f"Error: Model file {model_path} not found!")
        return

    print("Starting webcam processing...")
    print(f"Model: {model_path}")
    print(f"Output: {output_video}")
    print("-" * 50)

    success = process_webcam_with_model(model_path, output_video)

    if success:
        print("\n[SUCCESS] Webcam processing completed successfully!")
    else:
        print("\n[ERROR] Webcam processing failed!")

if __name__ == "__main__":
    main()
