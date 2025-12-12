from state import AgentState, Scene
from tools import generate_script, generate_storyboard_details, generate_image, generate_video, analyze_images
from utils import compile_videos, swap_video_audio
import os
import json

def script_node(state: AgentState):
    if state.get("script"):
        print("--- Using Provided Script ---")
        return {"script": state["script"]}
    
    print("--- Generating Script ---")
    script = generate_script(state["character_description"])
    return {"script": script}

def analysis_node(state: AgentState):
    print("--- Analyzing Images ---")
    # Determine input images
    char_img = state["character_image_path"]
    
    analysis_result = analyze_images(char_img)
    return analysis_result

def storyboard_node(state: AgentState):
    print("--- Storyboarding ---")
    script = state["script"]
    
    # Updated call with background/scene analysis
    scenes_data = generate_storyboard_details(
        script, 
        state["character_analysis"], 
        state.get("background_analysis", "")
    )
    
    scenes = []
    
    output_dir = "output"
    os.makedirs(output_dir, exist_ok=True)
    
    # Prioritize Hero > Character (Hero is now just character concept if we had one, but we removed hero node)
    # Just use character image
    reference_images = [state["character_image_path"]]
    
    for i, scene_data in enumerate(scenes_data):
        scene_num = scene_data.get("scene_number", i+1)
        print(f"Processing Scene {scene_num}")
        
        # Extract prompts and descriptions based on JSON structure
        prompts = scene_data.get("prompts", {})
        action_desc = scene_data.get("action_physics", "")
        
        start_prompt = prompts.get("start_frame", f"{action_desc} - Start Frame")
        video_prompt_text = prompts.get("video_generation", json.dumps(scene_data))
        end_prompt = prompts.get("end_frame", f"{action_desc} - End Frame")

        try:
            with open("prompts_debug.txt", "a") as f:
                f.write(f"--- Scene {scene_num} ---\n")
                f.write(f"Start Prompt: {start_prompt}\n")
                f.write(f"Video Prompt: {video_prompt_text}\n")
                f.write(f"End Prompt: {end_prompt}\n")
                f.write(f"Raw Prompts Dict: {prompts}\n\n")
        except Exception as e:
            print(f"Error writing debug log: {e}")       
        
        print(f"DEBUG: Scene {scene_num} Start Prompt: {start_prompt}")
        print(f"DEBUG: Scene {scene_num} Video Prompt: {video_prompt_text}")
        print(f"DEBUG: Scene {scene_num} End Prompt: {end_prompt}")

        # Generate Start Frame
        start_frame_path = f"{output_dir}/scene_{scene_num}_start.png"
        
        # Generate initial start frame (might be overwritten by video chain later)
        generate_image(start_prompt, start_frame_path, reference_images)
            
        # Generate End Frame
        end_frame_path = f"{output_dir}/scene_{scene_num}_end.png"
        generate_image(end_prompt, end_frame_path, reference_images)
        
        # Robust extraction for nested dicts
        visual_consistency = scene_data.get("visual_consistency", {})
        if isinstance(visual_consistency, str):
             visual_consistency = {"environment_details": visual_consistency} 
             
        audio_layer = scene_data.get("audio_layer", {})
        if isinstance(audio_layer, str):
            audio_layer = {"voice_direction": audio_layer}

        scene: Scene = {
            "scene_number": scene_num,
            "character_registry": str(visual_consistency), 
            "product_registry": "", 
            "dialogue": scene_data.get("script_segment", ""),
            "dialogue_instructions": audio_layer,
            "scene_environment": str(visual_consistency.get("environment_details","")),
            "action_description": action_desc,
            "prompt_keywords": "", # Simplified
            "script_segment": scene_data.get("script_segment", ""), 
            "visual_description": action_desc, 
            "video_prompt": video_prompt_text,
            "start_frame_path": start_frame_path,
            "end_frame_path": end_frame_path,
            "video_path": None,
            "start_frame_prompt": start_prompt,
            "video_generation_prompt": video_prompt_text,
            "end_frame_prompt": end_prompt
        }
        scenes.append(scene)
        
    return {"scenes": scenes}

import logging

def video_generation_node(state: AgentState):
    logging.info("--- Generating Videos ---")
    scenes = state["scenes"]
    output_dir = "output"
    
    # We need to process sequentially now because Scene N might depend on Scene N-1's video
    from tools import extract_last_frame
    
    previous_video_path = None
    
    for i, scene in enumerate(scenes):
        logging.info(f"Generating video for Scene {scene['scene_number']}")
        video_path = f"{output_dir}/scene_{scene['scene_number']}.mp4"
        
        # If this is not the first scene, and we have a previous video
        if i > 0 and previous_video_path and os.path.exists(previous_video_path):
            # Extract last frame from previous video
            extracted_start_frame = f"{output_dir}/scene_{scene['scene_number']}_extracted_start.png"
            logging.info(f"Extracting last frame from {previous_video_path} for Scene {scene['scene_number']} start.")
            
            if extract_last_frame(previous_video_path, extracted_start_frame):
                # Update the start frame path for this scene
                scene["start_frame_path"] = extracted_start_frame
                logging.info(f"Updated Scene {scene['scene_number']} start frame to: {extracted_start_frame}")
            else:
                 logging.error(f"Failed to extract frame from {previous_video_path}.")
        
        video_output = generate_video(
            scene["video_prompt"], 
            scene["start_frame_path"],
            scene["end_frame_path"],
            video_path
        )
        
        if video_output:
            scene["video_path"] = video_output
            previous_video_path = video_output
            logging.info(f"Video generated successfully for Scene {scene['scene_number']}")
        else:
             # Fallback to mock video for verification if API fails (e.g. Quota/Resource Exhausted)
             logging.warning(f"Video generation failed for Scene {scene['scene_number']}. Creating mock video for verification flow.")
             from moviepy import ImageClip
             mock_video_path = video_path
             if os.path.exists(scene["start_frame_path"]):
                 try:
                     clip = ImageClip(scene["start_frame_path"]).with_duration(2)
                     clip.write_videofile(mock_video_path, fps=24, codec="libx264", verbose=False, logger=None)
                     scene["video_path"] = mock_video_path
                     previous_video_path = mock_video_path
                     logging.info(f"Mock video created: {mock_video_path}")
                 except Exception as e:
                     logging.error(f"Failed to create mock video: {e}")
                     previous_video_path = None
             else:
                 logging.error(f"Start frame not found: {scene['start_frame_path']}")
                 previous_video_path = None
        
    return {"scenes": scenes}

def compilation_node(state: AgentState):
    print("--- Compiling Video ---")
    scenes = state["scenes"]
    video_paths = [s["video_path"] for s in scenes if s["video_path"] and os.path.exists(s["video_path"])]
    
    if video_paths:
        final_path = "output/final_ad.mp4"
        compile_videos(video_paths, final_path)
        
        # Audio Swap Integration
        print("--- Swapping Audio ---")
        swapped_path = "output/final_ad_swapped.mp4"
        voice_id = "BzWc3iJ0MiRdqIo6RCvM" # Justin
        
        final_swapped_path = swap_video_audio(final_path, swapped_path, voice_id)
        
        if final_swapped_path:
             return {"final_video_path": final_swapped_path}
        else:
             print("Audio swap failed, returning original compilation.")
             return {"final_video_path": final_path}
    else:
        print("No videos to compile.")
        return {"final_video_path": None}
