# from moviepy import VideoFileClip, concatenate_videoclips
# import os

# def compile_videos(video_paths: list[str], output_path: str) -> str:
#     """
#     Concatenates a list of video files into a single video.
#     """
#     try:
#         clips = [VideoFileClip(path) for path in video_paths]
#         final_clip = concatenate_videoclips(clips)
#         final_clip.write_videofile(output_path, codec="libx264", audio_codec="aac")
#         return output_path
#     except Exception as e:
#         print(f"Error compiling videos: {e}")
#         return ""


from moviepy import VideoFileClip, concatenate_videoclips
import os
import io

def compile_videos(video_paths: list[str], output_path: str) -> str:
    """
    Concatenates a list of video files into a single video,
    trimming the last 0.1 seconds from each clip to ensure smooth transitions.
    """
    try:
        clips = []
        for path in video_paths:
            clip = VideoFileClip(path)
            # Only trim if the clip is longer than 0.1s to prevent errors
            if clip.duration > 0.1:
                clip = clip.subclipped(0, clip.duration - 0.1)
            clips.append(clip)

        final_clip = concatenate_videoclips(clips)
        final_clip.write_videofile(output_path, codec="libx264", audio_codec="aac")
        
        # Close the clips to release resources
        final_clip.close()
        for clip in clips:
            clip.close()
            
        return output_path
    except Exception as e:
        print(f"Error compiling videos: {e}")
        return ""

from elevenlabs.client import ElevenLabs
from elevenlabs import save
import time

def swap_video_audio(video_path: str, output_path: str, voice_id: str = "21m00Tcm4TlvDq8ikWAM") -> str:
    """
    Extracts audio from a video, converts it using ElevenLabs STS, 
    and replaces the original audio with the new one.
    """
    try:
        print(f"--- Starting Audio Swap for {video_path} ---")
        
        # 1. Extract Audio
        clip = VideoFileClip(video_path)
        if clip.audio is None:
            print("Video has no audio.")
            return ""
            
        audio_path = "temp_audio.mp3"
        print(f"Extracting audio to {audio_path}...")
        clip.audio.write_audiofile(audio_path, codec="mp3", logger=None)
        
        # 2. Convert Audio with ElevenLabs
        api_key = os.getenv("ELEVENLABS_API_KEY")
        if not api_key:
            print("ELEVENLABS_API_KEY not found in environment variables.")
            clip.close()
            return ""
            
        client = ElevenLabs(api_key=api_key)
        
        # Read into memory to avoid file locking issues
        with open(audio_path, "rb") as f:
            audio_data = f.read()

        print(f"Converting audio using Voice ID: {voice_id}...")
        start_time = time.time()
            
        # Perform Speech-to-Speech conversion
        # Note: accurate model_id for STS is required, 'eleven_english_sts_v2' or 'eleven_multilingual_sts_v2'
        audio_stream = client.speech_to_speech.convert(
            voice_id=voice_id,
            audio=io.BytesIO(audio_data), 
            model_id="eleven_multilingual_sts_v2",
            output_format="mp3_44100_128",
        )
        
        new_audio_path = "temp_swapped_audio.mp3"
        save(audio_stream, new_audio_path)
        print(f"Audio conversion completed in {time.time() - start_time:.2f}s")
        
        # 3. Replace Audio in Video
        print("Merging new audio with video...")
        from moviepy.audio.io.AudioFileClip import AudioFileClip
        
        new_audio = AudioFileClip(new_audio_path)
        
        # Ensure new audio duration matches video (or at least handle discrepancies?)
        # For STS, duration should be preserved, but let's be safe.
        if hasattr(clip, "with_audio"):
            final_clip = clip.with_audio(new_audio)
        else:
             # Fallback for older versions or direct assignment if API differs wildly
             clip.audio = new_audio
             final_clip = clip
        
        final_clip.write_videofile(output_path, codec="libx264", audio_codec="aac", logger=None)
        
        # Cleanup
        clip.close()
        new_audio.close()
        final_clip.close()
        
        if os.path.exists(audio_path):
            os.remove(audio_path)
        if os.path.exists(new_audio_path):
            os.remove(new_audio_path)
            
        print(f"Video with swapped audio saved to: {output_path}")
        return output_path

    except Exception as e:
        print(f"Error swapping audio: {e}")
        return ""
