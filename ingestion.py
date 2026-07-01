import cv2
import time
import base64
import argparse
import requests

# URL of the local VisionStream-IO backend orchestrator
SERVER_URL = "http://127.0.0.1:8000/stream"

def encode_frame_to_base64(frame):
    """Converts a raw video frame to a Base64 JPEG data URL."""
    _, buffer = cv2.imencode('.jpg', frame)
    jpg_as_text = base64.b64encode(buffer).decode('utf-8')
    return f"data:image/jpeg;base64,{jpg_as_text}"

def start_livestream(source):
    """
    Captures video from a webcam, an MP4 file, or an RTSP stream,
    downsamples it to 1 Hz, and posts it to the backend.
    """
    # Try converting to an integer in case the user passed a local webcam index (e.g., "0")
    try:
        video_input = int(source)
        print(f"🔌 [VisionStream-IO] Attempting to open local webcam index: {video_input}")
    except ValueError:
        # Otherwise, treat it as a file path string (.mp4) or streaming URL (rtsp://)
        video_input = source
        print(f"🎬 [VisionStream-IO] Attempting to open stream/file source: {video_input}")

    cap = cv2.VideoCapture(video_input)
    
    if not cap.isOpened():
        print(f"❌ Error: Could not open video source '{source}'.")
        print("Please verify file paths, webcam permissions, or network streaming paths.")
        return

    print("🚀 VisionStream-IO Ingestion engine running. Streaming at 1 Hz... Press 'q' to quit.")
    
    try:
        while True:
            start_time = time.time()
            ret, frame = cap.read()
            
            # If an MP4 video ends, rewind it to simulate an infinite live stream feed
            if not ret:
                if isinstance(video_input, str) and not video_input.startswith("rtsp"):
                    print("🔄 Video ended. Rewinding to simulate a continuous live stream...")
                    cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
                    continue
                else:
                    print("🛑 Live stream disconnected or failed to read frame.")
                    break

            # Process and encode the visual frame
            base64_frame = encode_frame_to_base64(frame)
            
            # Match the payload to the unified cross-platform session schema
            payload = {
                "session_id": "visionstream-cross-platform-session",
                "timestamp": int(start_time),
                "frame_data": base64_frame,
                "user_query": ""
            }

            try:
                response = requests.post(SERVER_URL, json=payload, timeout=0.9)
                print(f"[{time.strftime('%X')}] Frame sent. Server Action: {response.json().get('action')}")
            except requests.exceptions.RequestException:
                print(f"[{time.strftime('%X')}] Frame dropped (Server offline).")

            # Display the video frame locally
            cv2.imshow('VisionStream-IO Ingestion Window', frame)
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break

            # Maintain a strict 1 Hz pacing interval constraint
            elapsed_time = time.time() - start_time
            sleep_time = max(0, 1.0 - elapsed_time)
            time.sleep(sleep_time)

    finally:
        cap.release()
        cv2.destroyAllWindows()

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="VisionStream-IO Cross-Platform Ingestion Script")
    parser.add_argument(
        "--source", 
        type=str, 
        default="0", 
        help="Input source: '0' for webcam, 'filename.mp4' for video files, or 'rtsp://...' for live network streams"
    )
    args = parser.parse_args()
    
    start_livestream(source=args.source)