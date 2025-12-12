import os
from dotenv import load_dotenv
from utils import swap_video_audio

# Load environment variables
load_dotenv()

def main():
    print("--- Audio Swapping Test Script ---")
    
    # Default paths
    default_video_path = "output/final_ad.mp4"
    default_voice_id = "z3FNMrCvtM1IHj84qvbr" # Justin
    
    # Get user input or use defaults
    video_path = input(f"Enter video path (default: {default_video_path}): ").strip()
    if not video_path:
        video_path = default_video_path
        
    voice_id = input(f"Enter Voice ID (default: {default_voice_id}): ").strip()
    if not voice_id:
        voice_id = default_voice_id
        
    if not os.path.exists(video_path):
        print(f"Error: Video file not found at {video_path}")
        return

    # Define output path
    output_dir = "output"
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
        
    output_path = os.path.join(output_dir, "final_ad_audio_swapped.mp4")
    
    print(f"Processing video: {video_path}")
    print(f"Target Voice ID: {voice_id}")
    print(f"Output will be saved to: {output_path}")
    
    # Run the swap
    result = swap_video_audio(video_path, output_path, voice_id)
    
    if result:
        print("Success! Audio swapped successfully.")
    else:
        print("Failed to swap audio.")

if __name__ == "__main__":
    main()
