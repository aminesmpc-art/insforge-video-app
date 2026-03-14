#!/usr/bin/env python3
"""
Reverse Engineering Director - Deep Analysis Workflow

Uses Gemini 3 with Deep Think reasoning to reverse-engineer videos into:
- Nano Banana Pro image prompts (static first frame)
- Veo 3.1 motion prompts (physics and dynamics)

Outputs structured JSON for creative recreation workflows.
"""

import argparse
import json
import time
import re
import sys
from pathlib import Path

from dotenv import load_dotenv
import os

from google import genai
from google.genai import types


# ============================================================================
# Configuration
# ============================================================================

# System instruction for the model
SYSTEM_INSTRUCTION = """You are an expert Film Director and Visual Engineer.
Your specific goal is to reverse-engineer video footage into two distinct prompt streams:
1. 'Nano Banana Pro' (Static Image Generation): Focus on texture, lighting, lens, 8k detail.
2. 'Veo 3.1' (Video Dynamics): Focus on physics, gravity, wind, and camera movement."""

# The Deep Analysis prompt
DEEP_ANALYSIS_PROMPT = """Analyze this video with 'Deep Think' reasoning.

First, understand the SOUL of this video - What is the mood? The narrative? The visual style?

Then break it down into individual shots. For each distinct cut/scene, generate a JSON object.

**For "nanobanan_prompt" (Static First Frame):**
- Subject: Describe in hyper-detail (age, clothing textures, skin, expression, pose)
- Environment: Background, props, atmosphere, depth
- Lighting: Direction, color temperature, volumetric, shadows
- Camera: Lens (35mm, 85mm, anamorphic), aperture, depth of field
- Style: Color grade, film stock look
- End with: "Cinematic, Photorealistic, 8k, shot on Arri Alexa"

**For "veo_prompt" (Motion & Physics):**
- Camera: Pan, tilt, dolly, zoom, tracking, handheld shake, vertigo effect
- Action: What the subject does (walking, turning, accelerating)
- Physics: Gravity, weight, wind effects, fabric movement, debris, particles
- Speed: Slow motion, real-time, time-lapse, smooth or dynamic
- End with: "smooth motion, high quality, cinematic"

**OUTPUT FORMAT (Strict JSON, no markdown):**
{
  "video_concept": "Overall mood, narrative, and visual style summary...",
  "shots": [
    {
      "shot_id": 1,
      "time_range": "00:00 - 00:04",
      "nanobanan_prompt": "Subject: [Hyper-detailed description]. Environment: [Setting details]. Lighting: [Type, direction, color]. Camera: [Lens, aperture]. Cinematic, Photorealistic, 8k, shot on Arri Alexa.",
      "veo_prompt": "Camera: [Movement type]. Action: [Subject motion]. Physics: [Gravity/wind effects]. Speed: [Pacing]. smooth motion, high quality, cinematic."
    }
  ]
}

Analyze the ENTIRE video now. Be extremely detailed."""

# Safety settings for creative freedom
SAFETY_SETTINGS = [
    types.SafetySetting(
        category="HARM_CATEGORY_HARASSMENT",
        threshold="BLOCK_NONE"
    ),
    types.SafetySetting(
        category="HARM_CATEGORY_HATE_SPEECH", 
        threshold="BLOCK_NONE"
    ),
    types.SafetySetting(
        category="HARM_CATEGORY_SEXUALLY_EXPLICIT",
        threshold="BLOCK_NONE"
    ),
    types.SafetySetting(
        category="HARM_CATEGORY_DANGEROUS_CONTENT",
        threshold="BLOCK_NONE"
    ),
]


# ============================================================================
# Helper Functions
# ============================================================================

def load_api_key():
    """Load the Gemini API key from .agent/.env file."""
    script_dir = Path(__file__).parent.resolve()
    project_root = script_dir.parent
    env_path = project_root / ".agent" / ".env"
    
    if not env_path.exists():
        raise ValueError(
            f"Environment file not found at: {env_path}\n"
            f"Please create .agent/.env with your GEMINI_API_KEY"
        )
    
    load_dotenv(env_path)
    
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise ValueError(
            f"GEMINI_API_KEY not found in {env_path}\n"
            f"Please add the line: GEMINI_API_KEY=your_key_here"
        )
    
    return api_key


def upload_video(client, video_path: Path):
    """Upload a video file to the Gemini File API."""
    print(f"📤 Uploading '{video_path.name}'...", flush=True)
    
    uploaded_file = client.files.upload(file=video_path)
    
    print(f"✅ Upload complete. File URI: {uploaded_file.uri}", flush=True)
    return uploaded_file


def wait_for_processing(client, uploaded_file):
    """Wait for the video to finish processing on Gemini's servers."""
    print("⏳ Waiting for video processing", end="", flush=True)
    
    state = uploaded_file.state.name if hasattr(uploaded_file.state, 'name') else str(uploaded_file.state)
    print(f" (initial state: {state})", end="", flush=True)
    
    if state == "ACTIVE":
        print("\n✅ Video already processed!", flush=True)
        return uploaded_file
    
    time.sleep(3)
    
    max_retries = 120
    retry_count = 0
    
    while retry_count < max_retries:
        try:
            file_status = client.files.get(name=uploaded_file.name)
            state = file_status.state.name if hasattr(file_status.state, 'name') else str(file_status.state)
            
            if state == "ACTIVE":
                print("\n✅ Video processing complete!", flush=True)
                return file_status
            elif state == "FAILED":
                print("\n❌ Video processing failed!", flush=True)
                raise RuntimeError(f"Video processing failed: {file_status}")
            else:
                print(".", end="", flush=True)
                time.sleep(2)
                retry_count += 1
        except Exception as e:
            error_str = str(e)
            if "NOT_FOUND" in error_str or "404" in error_str:
                print("~", end="", flush=True)
                time.sleep(3)
                retry_count += 1
            else:
                print(f"\n❌ Unexpected error: {e}", flush=True)
                raise
    
    print("\n⚠️ Max retries reached. Attempting to proceed...", flush=True)
    return uploaded_file


def analyze_video(client, processed_file, max_retries=5, initial_delay=10):
    """Send the video to Gemini 3 for deep analysis with retry logic."""
    print("🎬 Running Deep Analysis with Gemini 3...", flush=True)
    
    delay = initial_delay
    last_error = None
    
    for attempt in range(1, max_retries + 1):
        try:
            # Gemini 3 with system instruction and high token limit
            response = client.models.generate_content(
                model="gemini-3-flash-preview",  # Fast Gemini 3
                contents=[processed_file, DEEP_ANALYSIS_PROMPT],
                config=types.GenerateContentConfig(
                    system_instruction=SYSTEM_INSTRUCTION,
                    temperature=0.7,
                    max_output_tokens=8192,
                    safety_settings=SAFETY_SETTINGS,
                )
            )
            
            print("✅ Deep Analysis complete!", flush=True)
            return response.text
            
        except Exception as e:
            error_str = str(e)
            last_error = e
            
            if "429" in error_str or "RESOURCE_EXHAUSTED" in error_str:
                if attempt < max_retries:
                    print(f"⏳ Rate limit hit. Waiting {delay}s before retry ({attempt}/{max_retries})...", flush=True)
                    time.sleep(delay)
                    delay *= 2
                else:
                    print(f"❌ Max retries reached. Rate limit still active.", flush=True)
                    raise
            else:
                raise
    
    raise last_error


def clean_json_response(text: str) -> str:
    """Remove markdown code fencing from the response."""
    # Remove ```json ... ``` or ``` ... ``` blocks
    pattern = r'^```(?:json)?\s*\n?(.*?)\n?```\s*$'
    match = re.match(pattern, text.strip(), re.DOTALL | re.IGNORECASE)
    
    if match:
        return match.group(1).strip()
    
    # Also try to remove just leading/trailing fences
    text = re.sub(r'^```(?:json)?\s*\n?', '', text.strip())
    text = re.sub(r'\n?```\s*$', '', text)
    
    return text.strip()


def validate_json(json_str: str) -> dict:
    """Validate and parse the JSON response."""
    try:
        data = json.loads(json_str)
        
        # Validate structure
        if "shots" not in data:
            raise ValueError("Missing 'shots' field")
        if not isinstance(data["shots"], list):
            raise ValueError("'shots' must be a list")
        
        # Validate each shot
        for i, shot in enumerate(data["shots"]):
            required = ["shot_id", "time_range", "nanobanan_prompt", "veo_prompt"]
            for field in required:
                if field not in shot:
                    raise ValueError(f"Shot {i+1} missing required field: {field}")
        
        return data
        
    except json.JSONDecodeError as e:
        raise ValueError(f"Invalid JSON: {e}")


# ============================================================================
# Main Entry Point
# ============================================================================

def main():
    parser = argparse.ArgumentParser(
        description="Deep Analysis: Reverse engineer a video into Nano Banana & Veo prompts.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Example usage:
  python analyze_video.py my_video.mp4
  python analyze_video.py my_video.mp4 --output prompts.json

Output Structure:
  - video_concept: Overall mood and narrative (optional)
  - shots[].shot_id: Shot number
  - shots[].time_range: Start-end timestamp  
  - shots[].nanobanan_prompt: Hyper-detailed first frame for image gen
  - shots[].veo_prompt: Motion/physics prompt for video gen
        """
    )
    
    parser.add_argument(
        "video_path",
        type=str,
        help="Path to the input video file"
    )
    
    parser.add_argument(
        "--output", "-o",
        type=str,
        default=None,
        help="Path to save the JSON output (prints to stdout if not specified)"
    )
    
    args = parser.parse_args()
    
    # Validate video path
    video_path = Path(args.video_path)
    if not video_path.exists():
        print(f"❌ Error: Video file not found: {video_path}", file=sys.stderr)
        sys.exit(1)
    
    try:
        # Load API key
        api_key = load_api_key()
        
        # Initialize client
        client = genai.Client(api_key=api_key)
        
        # Upload video
        uploaded_file = upload_video(client, video_path)
        
        # Wait for processing (poll until ACTIVE)
        processed_file = wait_for_processing(client, uploaded_file)
        
        # Run deep analysis
        raw_response = analyze_video(client, processed_file)
        
        # Clean and validate the response
        json_str = clean_json_response(raw_response)
        data = validate_json(json_str)
        
        # Print video concept if available
        if "video_concept" in data:
            print("\n" + "=" * 60)
            print("🎬 VIDEO CONCEPT (Did the AI 'get the idea'?)")
            print("=" * 60)
            print(f"\n{data['video_concept']}\n")
            print("=" * 60)
        
        # Pretty print output
        formatted_json = json.dumps(data, indent=2, ensure_ascii=False)
        
        # Output results
        if args.output:
            output_path = Path(args.output)
            output_path.write_text(formatted_json, encoding="utf-8")
            print(f"\n📁 Analysis saved to: {output_path}")
            print(f"🎬 Detected {len(data['shots'])} shot(s)")
        else:
            print("\nFULL ANALYSIS (JSON):\n")
            print(formatted_json)
        
    except ValueError as e:
        print(f"❌ Configuration Error: {e}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"❌ Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
