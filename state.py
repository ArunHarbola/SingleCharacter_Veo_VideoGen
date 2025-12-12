from typing import List, Dict, TypedDict, Optional

class Scene(TypedDict):
    scene_number: int
    character_registry: str
    product_registry: str
    dialogue: str
    dialogue_instructions: Dict[str, str]
    scene_environment: str
    action_description: str
    prompt_keywords: str
    script_segment: str
    visual_description: str
    video_prompt: str
    start_frame_path: Optional[str]
    end_frame_path: Optional[str]
    video_path: Optional[str]
    start_frame_prompt: str
    video_generation_prompt: str
    end_frame_prompt: str

class AgentState(TypedDict):
    character_image_path: str
    character_analysis: str
    background_analysis: Optional[str]
    character_description: str
    script: Optional[str]
    scenes: List[Scene]
    final_video_path: Optional[str]
