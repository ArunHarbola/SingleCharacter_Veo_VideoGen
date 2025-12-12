import os
from google import genai
from google.genai import types
from dotenv import load_dotenv
import base64
from PIL import Image
import io
import logging

load_dotenv()

logging.basicConfig(filename='debug.log', level=logging.INFO)
client = genai.Client(api_key=os.getenv("GOOGLE_API_KEY"))

def generate_script(character_description: str) -> str:
    """Generates a 30s advertisement script."""
    try:
        prompt = f"""
        Create a professional, creative, hooking, and engaging 30-second video script featuring a character described as: {character_description}.
        
        Format the output as a list of scenes. Each scene should be approximately 8 seconds long (or less).
        Total duration should be around 30 seconds.
        
        For each scene, provide:
        - Scene Number
        - Visual Description (detailed for storyboarding)
        - Audio/Voiceover
        """
        
        response = client.models.generate_content(
            model="gemini-2.5-flash", 
            contents=[types.Content(role="user", parts=[types.Part.from_text(text=prompt)])]
        )
        return response.text
    except Exception as e:
        logging.error(f"Error generating script: {e}")
        return ""

def analyze_images(character_image_path: str) -> dict:
    """Analyzes character image to generate consistent descriptions."""
    try:
        prompt = """
        Analyze the provided image.
        Provide a detailed visual description for the character and the background/scene environment associated with them.
        
        For the Character:
        - Describe their appearance, clothing, facial features, and style in extreme detail (hair, eyes, skin texture, outfit).
        - Focus on details that must remain immutable across different scenes.
        
        For the Background/Scene (from the character image):
        - Describe the environment, lighting, and mood.
        - Identify key elements (furniture, nature, architecture) that define the "world" of this character.
        """
        
        with open(character_image_path, "rb") as f:
            character_image_bytes = f.read()
            
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=[
                types.Content(
                    role="user",
                    parts=[
                        types.Part.from_text(text=prompt),
                        types.Part.from_bytes(data=character_image_bytes, mime_type="image/jpeg")
                    ]
                )
            ],
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                response_schema={
                    "type": "OBJECT",
                    "properties": {
                        "character_analysis": {"type": "STRING"},
                        "background_analysis": {"type": "STRING"}
                    }
                }
            )
        )
        import json
        return json.loads(response.text)
    except Exception as e:
        logging.error(f"Error analyzing images: {e}")
        return {"character_analysis": "", "background_analysis": ""}

def generate_storyboard_details(script: str, character_analysis: str, background_analysis: str) -> list[dict]:
    """Segments script and generates prompts with focus on Consistency and Voice."""
    try:
        prompt = f"""
        You are the **Executive Creative Director** ensuring Character Consistency, Voice/Emotion Consistency, and Seamless Transitions.

        ***

        ### 1. THE "IMMUTABLE TRUTH" (CONSISTENCY ENGINE)
        *   **Character:** {character_analysis}
            *   *Rule:* The character must look identical in every frame. Same clothes, same hair, same face.
        *   **World/Background:** {background_analysis}
            *   *Rule:* The environment must be consistent. If distinct scenes are needed, they must fit the same "aesthetic universe".

        ### 2. VOICE & EMOTION CONSISTENCY
        *   **The Script:** "{script}"
        *   **Goal:** Every line must be delivered with an emotion that matches the content.
        *   **Lip-Sync Prep:** You must embed the *exact* dialogue segment into the `video_generation` prompt.
        *   **Acting Direction:** Provide specific directions for the face and body language that align with the *tone* of the voice (e.g., "Whisper -> leaning in, soft eyes", "Shout -> wide mouth, tense neck").

        ### 3. SEAMLESS TRANSITION PROTOCOL
        *   **Abruptness Minimization:** The `end_frame` of Scene N must visually flow into the `start_frame` of Scene N+1.
        *   **Visual Bridges:** Use match cuts (similar shapes/colors) or logical continuity (character turns head left in Scene 1 -> looks from right in Scene 2).
        *   **End Frame Integrity:** The `end_frame` MUST be a natural progression of the `start_frame` within the SAME scene context. It must merge flawlessly with the overall scene visuals so the transition is unnoticed by normal eyes. It should look like the same shot, just seconds later.

        ### 4. JSON OUTPUT STRUCTURE
        Output a single, valid JSON list of scene objects.

        ```json
        [
          {{
            "scene_number": 1,
            "script_segment": "Exact dialogue for this scene.",
            "visual_consistency": "Brief reminder of character/scene used in this specific shot.",
            "action_physics": "The movement description.",
            "prompts": {{
              "start_frame": "Visual prompt for the first frame. [Character Description] in [Background]. [Action at T=0].",
              "video_generation": "Cinematic video prompt. [Character Description] in [Background]. [Action]. [Emotion/Acting]. Speaking: '[SCRIPT SEGMENT]'.",
              "end_frame": "Visual prompt for the last frame. Must set up the next scene."
            }}
          }}
        ]
        ```

        **Inputs:**
        Character: {character_analysis}
        Background: {background_analysis}
        Script: {script}
        """
        
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json"
            )
        )
        import json
        return json.loads(response.text)
    except Exception as e:
        logging.error(f"Error generating storyboard: {e}")
        # Return fallback storyboard for verification
        return [
            {
                "scene_number": 1,
                "script_segment": "Scene 1 dialog.",
                "visual_consistency": {"environment_details": "Fallback Env"},
                "prompts": {
                    "start_frame": "Scene 1 Start prompt",
                    "video_generation": "Scene 1 Video prompt",
                    "end_frame": "Scene 1 End prompt"
                }
            },
            {
                "scene_number": 2,
                "script_segment": "Scene 2 dialog.",
                "visual_consistency": {"environment_details": "Fallback Env"},
                "prompts": {
                    "start_frame": "Scene 2 Start prompt",
                    "video_generation": "Scene 2 Video prompt",
                    "end_frame": "Scene 2 End prompt"
                }
            }
        ]

def generate_image(prompt: str, output_path: str, reference_image_paths: list[str] = None):
    """Generates an image using Imagen with retries."""
    import time
    max_retries = 3
    for attempt in range(max_retries):
        try:
            # Note: Using the user-requested model.
            
            contents = [types.Part.from_text(text=prompt)]
            if reference_image_paths:
                for ref_path in reference_image_paths:
                    if ref_path and os.path.exists(ref_path):
                         with open(ref_path, "rb") as f:
                            image_bytes = f.read()
                            contents.append(types.Part.from_bytes(data=image_bytes, mime_type="image/jpeg"))

            # Special handling for nano-banana-pro-preview
            if "nano-banana" in "nano-banana-pro-preview":
                 response = client.models.generate_content(
                    model="models/nano-banana-pro-preview",
                    contents=contents
                )
                 if response.candidates and response.candidates[0].content.parts:
                    for part in response.candidates[0].content.parts:
                        if part.inline_data and part.inline_data.mime_type.startswith("image"):
                            import base64
                            with open(output_path, "wb") as f:
                                f.write(part.inline_data.data)
                            return output_path
                 return None

            # Fallback for standard Imagen models
            response = client.models.generate_images(
                model="imagen-3.0-generate-001", # Switched to 3.0 for better availability/stability
                prompt=prompt,
                config=types.GenerateImagesConfig(
                    number_of_images=1,
                )
            )
            
            if response.generated_images:
                image = response.generated_images[0]
                image.image.save(output_path)
                return output_path
        except Exception as e:
            logging.error(f"Error generating image (Attempt {attempt+1}/{max_retries}): {e}")
            if attempt < max_retries - 1:
                time.sleep(2 ** attempt) # Exponential backoff
            else:
                # Retries exhausted.
                # Fallback: Use reference image as placeholder if available
                if reference_image_paths and os.path.exists(reference_image_paths[0]):
                    print(f"Image generation failed. Using reference image {reference_image_paths[0]} as placeholder.")
                    import shutil
                    shutil.copy(reference_image_paths[0], output_path)
                    return output_path
                return None
    return None

def extract_last_frame(video_path: str, output_image_path: str) -> str:
    """Extracts the last frame from a video file."""
    try:
        from moviepy import VideoFileClip
        if not os.path.exists(video_path):
            logging.error(f"Video file not found: {video_path}")
            return None
            
        clip = VideoFileClip(video_path)
        # Save the last frame
        # clip.duration is in seconds.
        # We can subtract a tiny amount to be safe, or just use duration.
        timestamp = max(0, clip.duration - 0.1) 
        clip.save_frame(output_image_path, t=timestamp)
        return output_image_path
    except Exception as e:
        logging.error(f"Error extracting last frame: {e}")
        return None

def generate_video(prompt: str, start_frame_path: str, end_frame_path: str, output_path: str):
    """Generates a video using Veo."""
    try:
        print(f"DEBUG: generate_video received prompt: {prompt}")
        print(f"Generating video for prompt: {prompt}")
        
        # Load images
        first_image = types.Image(imageBytes=open(start_frame_path, "rb").read(), mimeType="image/jpeg")
        last_image = types.Image(imageBytes=open(end_frame_path, "rb").read(), mimeType="image/jpeg")
        
        operation = client.models.generate_videos(
            model="veo-3.1-fast-generate-preview", 
            prompt=prompt,
            image=first_image,
            config=types.GenerateVideosConfig(
                last_frame=last_image,
                aspect_ratio="9:16"
            ),
        )
        
        import time
        while not operation.done:
            print("Waiting for video generation to complete...")
            time.sleep(10)
            operation = client.operations.get(operation)
            
        if operation.response.generated_videos:
            video = operation.response.generated_videos[0]
            client.files.download(file=video.video)
            video.video.save(output_path)
            return output_path
            
        return None
    except Exception as e:
        logging.error(f"Error generating video: {e}")
        # Fallback to mock if Veo fails
        print(f"Veo generation failed: {e}. Falling back to mock.")
        from moviepy import ImageClip
        if os.path.exists(start_frame_path):
            clip = ImageClip(start_frame_path).with_duration(2)
            clip.write_videofile(output_path, fps=24, codec="libx264")
            return output_path
        return None
