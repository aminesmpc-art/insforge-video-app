#!/usr/bin/env python3
"""
Veo 3.1 Fast Ingredients Generator

Takes a reference image (new product/character) and previous video analysis,
generates a production manifest for the Veo 3.1 Fast Ingredients Workflow.

Stack:
- IMAGE: Nano Banana Pro (Gemini 3 Image) - Character consistency & text
- VIDEO: Veo 3.1 Fast - Rapid Image-to-Video generation
"""

import argparse
import json
import re
import sys
import time
from pathlib import Path

from dotenv import load_dotenv
import os
import PIL.Image

from google import genai
from google.genai import types


# ============================================================================
# Configuration
# ============================================================================

SYSTEM_INSTRUCTION = """You are a Technical Director for Google DeepMind media tools.
Your stack is: 
1. IMAGE: 'Nano Banana Pro' (Gemini 3 Image) - Known for perfect text and character consistency.
2. VIDEO: 'Veo 3.1 Fast' - Known for rapid 'Image-to-Video' (Ingredients) generation."""

INGREDIENTS_PROMPT_TEMPLATE = """I have a Reference Image (New Product/Character) and a Scene List.
Generate a production manifest JSON for the **Veo 3.1 Fast Ingredients Workflow**.

**STEP 1: NANO BANANA PRO PROMPTS (The Ingredient)**
* **Goal:** Generate the "Anchor Frame" that ensures character consistency.
* **Syntax:** Use natural language but emphasize materials. 
* **Key Requirement:** If the scene has text (signs/labels), Nano Banana Pro handles it perfectly. Explicitly describe any text needed in the background.
* **Format:** "Cinematic shot of [Subject], [Environment], [Lighting]. Text '[Text]' visible on [Object]. Shot on 35mm."

**STEP 2: VEO 3.1 FAST PROMPTS (The Animation)**
* **Goal:** Rapid motion generation using the Image from Step 1 as the "Ingredient".
* **Mode:** `mode: "fast"`
* **Syntax:** Veo 3.1 prompts must be < 50 words and focus purely on *dynamics*.
* **Structure:** `[Primary Motion] + [Secondary Motion] + [Camera Move]`.
* **Example:** "The car drifts around the corner. Smoke rises quickly. Camera pans right to follow."

**STEP 3: JSON OUTPUT**
Output strictly valid JSON. No markdown code fences.
{{
  "project_name": "Veo_Fast_Remake",
  "new_subject_description": "What the AI identifies in the reference image...",
  "scenes": [
    {{
      "id": 1,
      "tool_config": {{
        "image_model": "nano-banana-pro",
        "video_model": "veo-3.1-fast-001"
      }},
      "nanobanan_prompt": "Cinematic shot of [Subject], [Environment], [Lighting]. Shot on 35mm.",
      "veo_prompt": "[Primary Motion]. [Secondary Motion]. [Camera Move].",
      "negative_prompt": "morphing, distortion, blur, bad hands"
    }}
  ]
}}

**SCENE ANALYSIS (Original Video Breakdown):**
{analysis_json}

Now analyze the Reference Image and generate the production manifest."""

# Safety settings for creative freedom
SAFETY_SETTINGS = [
    types.SafetySetting(category="HARM_CATEGORY_HARASSMENT", threshold="BLOCK_NONE"),
    types.SafetySetting(category="HARM_CATEGORY_HATE_SPEECH", threshold="BLOCK_NONE"),
    types.SafetySetting(category="HARM_CATEGORY_SEXUALLY_EXPLICIT", threshold="BLOCK_NONE"),
    types.SafetySetting(category="HARM_CATEGORY_DANGEROUS_CONTENT", threshold="BLOCK_NONE"),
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


def load_reference_image(image_path: Path) -> PIL.Image.Image:
    """Load and validate the reference image."""
    print(f"🖼️  Loading reference image: {image_path.name}", flush=True)
    
    if not image_path.exists():
        raise FileNotFoundError(f"Reference image not found: {image_path}")
    
    image = PIL.Image.open(image_path)
    print(f"✅ Image loaded: {image.size[0]}x{image.size[1]} pixels", flush=True)
    return image


def load_analysis(analysis_path: Path) -> dict:
    """Load the previous video analysis JSON."""
    print(f"📄 Loading analysis: {analysis_path.name}", flush=True)
    
    if not analysis_path.exists():
        raise FileNotFoundError(f"Analysis file not found: {analysis_path}")
    
    with open(analysis_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    shot_count = len(data.get('shots', data.get('scenes', [])))
    print(f"✅ Analysis loaded: {shot_count} shots", flush=True)
    return data


def generate_ingredients(client, reference_image: PIL.Image.Image, analysis: dict, max_retries=5, initial_delay=10):
    """Generate Veo 3.1 Fast Ingredients manifest using Gemini 3."""
    print("🎬 Generating Veo 3.1 Fast Ingredients manifest...", flush=True)
    
    # Format the prompt with the analysis JSON
    analysis_json = json.dumps(analysis, indent=2)
    prompt = INGREDIENTS_PROMPT_TEMPLATE.format(analysis_json=analysis_json)
    
    delay = initial_delay
    last_error = None
    
    for attempt in range(1, max_retries + 1):
        try:
            # Gemini 3 Pro for best understanding of prompting syntax
            response = client.models.generate_content(
                model="gemini-3-pro-preview",
                contents=[prompt, reference_image],
                config=types.GenerateContentConfig(
                    system_instruction=SYSTEM_INSTRUCTION,
                    temperature=0.7,
                    max_output_tokens=8192,
                    safety_settings=SAFETY_SETTINGS,
                )
            )
            
            print("✅ Ingredients manifest generated!", flush=True)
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
                    print(f"❌ Max retries reached.", flush=True)
                    raise
            else:
                raise
    
    raise last_error


def clean_json_response(text: str) -> str:
    """Remove markdown code fencing from the response."""
    pattern = r'^```(?:json)?\s*\n?(.*?)\n?```\s*$'
    match = re.match(pattern, text.strip(), re.DOTALL | re.IGNORECASE)
    
    if match:
        return match.group(1).strip()
    
    text = re.sub(r'^```(?:json)?\s*\n?', '', text.strip())
    text = re.sub(r'\n?```\s*$', '', text)
    
    return text.strip()


def validate_json(json_str: str) -> dict:
    """Validate and parse the JSON response."""
    try:
        data = json.loads(json_str)
        
        if "scenes" not in data:
            raise ValueError("Missing 'scenes' field")
        if not isinstance(data["scenes"], list):
            raise ValueError("'scenes' must be a list")
        
        for i, scene in enumerate(data["scenes"]):
            required = ["id", "nanobanan_prompt", "veo_prompt"]
            for field in required:
                if field not in scene:
                    raise ValueError(f"Scene {i+1} missing required field: {field}")
        
        return data
        
    except json.JSONDecodeError as e:
        raise ValueError(f"Invalid JSON: {e}")


# ============================================================================
# Main Entry Point
# ============================================================================

def main():
    parser = argparse.ArgumentParser(
        description="Generate Veo 3.1 Fast Ingredients manifest from reference + analysis.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Example usage:
  python generate_prompts.py reference.jpg analysis.json
  python generate_prompts.py reference.jpg analysis.json --output manifest.json

Output Structure:
  - project_name: Workflow identifier
  - new_subject_description: AI's interpretation of reference image
  - scenes[].tool_config: Model configuration
  - scenes[].nanobanan_prompt: Image prompt (Anchor Frame)
  - scenes[].veo_prompt: Video prompt (<50 words, dynamics only)
  - scenes[].negative_prompt: Things to avoid
        """
    )
    
    parser.add_argument(
        "reference_image",
        type=str,
        help="Path to the reference image (new product/character)"
    )
    
    parser.add_argument(
        "analysis_json",
        type=str,
        help="Path to the previous video analysis JSON"
    )
    
    parser.add_argument(
        "--output", "-o",
        type=str,
        default=None,
        help="Path to save the JSON output (prints to stdout if not specified)"
    )
    
    args = parser.parse_args()
    
    try:
        # Load API key
        api_key = load_api_key()
        
        # Initialize client
        client = genai.Client(api_key=api_key)
        
        # Load inputs
        reference_image = load_reference_image(Path(args.reference_image))
        analysis = load_analysis(Path(args.analysis_json))
        
        # Generate ingredients manifest
        raw_response = generate_ingredients(client, reference_image, analysis)
        
        # Clean and validate
        json_str = clean_json_response(raw_response)
        data = validate_json(json_str)
        
        # Print subject description for verification
        if "new_subject_description" in data:
            print("\n" + "=" * 60)
            print("🎭 NEW SUBJECT IDENTIFIED:")
            print("=" * 60)
            print(f"\n{data['new_subject_description']}\n")
            print("=" * 60)
        
        # Pretty format
        formatted_json = json.dumps(data, indent=2, ensure_ascii=False)
        
        # Output
        if args.output:
            output_path = Path(args.output)
            output_path.write_text(formatted_json, encoding="utf-8")
            print(f"\n📁 Ingredients manifest saved to: {output_path}")
            print(f"🎬 Generated {len(data['scenes'])} scene prompts")
            print(f"🔧 Stack: Nano Banana Pro → Veo 3.1 Fast")
        else:
            print("\nINGREDIENTS MANIFEST (JSON):\n")
            print(formatted_json)
        
    except FileNotFoundError as e:
        print(f"❌ File Error: {e}", file=sys.stderr)
        sys.exit(1)
    except ValueError as e:
        print(f"❌ Validation Error: {e}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"❌ Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
