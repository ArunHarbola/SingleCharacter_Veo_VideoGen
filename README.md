# AI Video Generation Agent (Consistent Character & Voice)

This project is an advanced AI-powered video generation pipeline designed to create professional, 30-second advertisement videos with **consistent characters** and **seamless transitions**. It leverages a suite of cutting-edge AI models from Google (Gemini, Imagen, Veo) and ElevenLabs to automate the entire production process, from scriptwriting to final video compilation.

## 🚀 Key Features

*   **Character Consistency Engine**: Analyzes an input character image using **Gemini 2.5 Flash** to create a detailed visual profile ("Immutable Truth"). This profile is enforced across all generated scenes to ensure the character looks the same throughout the video.
*   **Seamless Visual Transitions**: Implements a "Frame Continuity" system where the *last frame* of Scene N is extracted and used as the *start frame* for Scene N+1. This ensures fluid visual flow between disparate generated clips.
*   **Hybrid Generation Pipeline**:
    *   **Script & Storyboard**: Gemini 2.5 Flash.
    *   **Keyframes (Start/End)**: Imagen 3.0 (via `generate_images`).
    *   **Video Generation**: Veo 3.1 Fast (via `generate_videos`).
*   **Audio Replacement (Speech-to-Speech)**: Integrates with **ElevenLabs** to extract the generated audio, convert it to a professional voice (e.g., "Justin"), and re-sync it with the video, upgrading the production quality.
*   **LangGraph Orchestration**: The entire workflow is managed as a stateful graph using **LangGraph**, allowing for modularity, better error handling, and clear separation of concerns.

## 📂 Code Structure

The project is organized into modular components:

| File | Description |
| :--- | :--- |
| **`main.py`** | **Entry Point**. Initializes the `AgentState` with inputs (character image, description, script) and runs the LangGraph workflow. |
| **`graph.py`** | Defines the **LangGraph workflow**, connecting nodes (`script_generator` -> `analysis` -> `storyboard` -> `video` -> `compiler`). |
| **`agents.py`** | Contains the logic for each node in the graph. Handles the flow of data between state and tools. |
| **`tools.py`** | API Wrappers for **Google Gemini**, **Imagen**, and **Veo**. Handles retries, prompt engineering, and file I/O. |
| **`utils.py`** | Multimedia utilities. Handles **video compilation** (MoviePy) and **audio swapping** (ElevenLabs usage). |
| **`state.py`** | Defines the `AgentState` and `Scene` TypedDicts, ensuring type safety for data passed between agents. |
| **`output/`** | Generated assets (start/end frames, scene videos, final compiled video) are saved here. |

## 🛠️ Setup & Installation

1.  **Clone the repository**
2.  **Install Dependencies**
    ```bash
    pip install -r requirements.txt
    ```
    *Dependencies include: `langgraph`, `google-genai`, `moviepy`, `elevenlabs`, `cairo` (for MoviePy optional), etc.*

3.  **Configure Environment Variables**
    Create a `.env` file in the root directory and add your API keys:
    ```env
    GOOGLE_API_KEY=your_google_gemini_key
    ELEVENLABS_API_KEY=your_elevenlabs_key
    ```
    *Note: access to Veo and Imagen models requires approval/access in your Google Cloud or AI Studio project.*

4.  **Prepare Input Assets**
    *   Place your character image in the root directory (default expected: `char_007.jpg`).
    *   (Optional) Modify `main.py` to change the `character_description` or providing a custom `script`.

## 🏃 Usage

Run the main script to start the generation process:

```bash
python main.py
```

### The Workflow Process
1.  **Analysis**: The system analyzes `char_007.jpg` to understand the character's look.
2.  **Scripting**: If no script is provided, one is generated based on the products/character.
3.  **Storyboarding**: The script is broken down into ~8-second scenes. Detailed prompts are created for:
    *   **Start Frame**: The visual state at T=0.
    *   **Video Action**: The movement and dialogue.
    *   **End Frame**: The visual state at T=8.
4.  **Frame Generation**: Imagen generates the Start and End frames for scene 1.
5.  **Video Generation Loop**:
    *   **Scene 1**: Generates using created Start/End frames.
    *   **Scene 2...N**: Extracts the *last frame* of the previous video to use as the *start frame* for the current scene, ensuring continuity.
6.  **Compilation**: All scene videos are stitched together.
7.  **Audio Swap**: The audio track is replaced with a high-quality ElevenLabs voice.
8.  **Output**: Final video is saved to `output/final_ad_swapped.mp4`.

## 🧩 Architectural Diagram

```mermaid
graph TD
    Starting_Input(Input: Character Img + Script) --> Analysis_Node[Analysis Node]
    Analysis_Node --> Storyboard_Node[Storyboard Node]
    
    subgraph "Storyboarding"
    Storyboard_Node --> |Generate Prompts| Prompt_Gen
    Prompt_Gen --> |Generate Keyframes| Imagen_API[Imagen 3.0]
    end
    
    Imagen_API --> Video_Node[Video Generation Node]
    
    subgraph "Sequential Video Gen"
    Video_Node --> |Scene 1| Veo_API[Veo 3.1]
    Veo_API --> |Extract Last Frame| Frame_Extraction
    Frame_Extraction --> |Use as Scene 2 Start| Veo_API_2[Veo 3.1 (Scene 2)]
    end
    
    Video_Node --> Compilation_Node[Compilation Node]
    Compilation_Node --> |Stitch Videos| MoviePy
    MoviePy --> |Swap Audio| ElevenLabs_API
    ElevenLabs_API --> Final_Output(Final Video)
```
