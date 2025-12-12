import os
from graph import create_graph
from dotenv import load_dotenv

load_dotenv()

def main():
    print("Starting AI Video Generation Agent (Consistent Character & Voice)...")
    
    # Inputs
    character_image_path = "char_007.jpg"
    character_description = "A confident man."
    script = """
    SCENE 1: "Some shoes look good on a shelf… but these? They look better in motion."
    SCENE 2: "Believe me, they are pure magic."
    SCENE 3: "I don’t choose shoes just for the color—though this shade… it definitely turns heads."
    SCENE 4: "But it’s the build. The grip. The way it actually supports a full day of just… being out there."
    """ 

    if not os.path.exists(character_image_path):
        print(f"Error: {character_image_path} not found. Please place a character image in the directory.")
        return

    initial_state = {
        "character_image_path": character_image_path,
        "character_description": character_description,
        "script": script,
        "scenes": [],
        "final_video_path": None,
        "character_analysis": "",
        "background_analysis": ""
    }
    
    app = create_graph()
    result = app.invoke(initial_state)
    
    print("Workflow Completed!")
    if result.get("final_video_path"):
        print(f"Final Video saved to: {result['final_video_path']}")
    else:
        print("Failed to generate final video.")

if __name__ == "__main__":
    main()
