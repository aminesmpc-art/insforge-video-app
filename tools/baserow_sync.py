#!/usr/bin/env python3
"""
Baserow Sync - Log scene prompts to Baserow

Syncs the generated prompts from analysis.json to a Baserow table.
Baserow is an open-source Airtable alternative.
"""

import argparse
import json
import sys
from pathlib import Path

from dotenv import load_dotenv
import os
import requests


# ============================================================================
# Configuration
# ============================================================================

BASEROW_API_URL = "https://api.baserow.io/api"


# ============================================================================
# Helper Functions
# ============================================================================

def load_env():
    """Load environment variables from .agent/.env file."""
    script_dir = Path(__file__).parent.resolve()
    project_root = script_dir.parent
    env_path = project_root / ".agent" / ".env"
    
    if not env_path.exists():
        raise ValueError(f"Environment file not found at: {env_path}")
    
    load_dotenv(env_path)
    
    api_token = os.getenv("BASEROW_API_TOKEN")
    table_id = os.getenv("BASEROW_TABLE_ID")
    
    if not api_token:
        raise ValueError("BASEROW_API_TOKEN not found in .env")
    if not table_id:
        raise ValueError("BASEROW_TABLE_ID not found in .env")
    
    return api_token, table_id


def load_analysis(analysis_path: Path) -> dict:
    """Load the analysis JSON file."""
    print(f"📄 Loading analysis: {analysis_path.name}", flush=True)
    
    if not analysis_path.exists():
        raise FileNotFoundError(f"Analysis file not found: {analysis_path}")
    
    with open(analysis_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    return data


def create_baserow_row(api_token: str, table_id: str, fields: dict) -> dict:
    """Create a row in Baserow table."""
    url = f"{BASEROW_API_URL}/database/rows/table/{table_id}/?user_field_names=true"
    
    headers = {
        "Authorization": f"Token {api_token}",
        "Content-Type": "application/json"
    }
    
    response = requests.post(url, headers=headers, json=fields)
    
    if response.status_code in [200, 201]:
        return response.json()
    else:
        raise Exception(f"Baserow API error: {response.status_code} - {response.text}")


def create_batch_rows(api_token: str, table_id: str, rows: list) -> dict:
    """Create multiple rows in Baserow (batch API)."""
    url = f"{BASEROW_API_URL}/database/rows/table/{table_id}/batch/?user_field_names=true"
    
    headers = {
        "Authorization": f"Token {api_token}",
        "Content-Type": "application/json"
    }
    
    payload = {"items": rows}
    
    response = requests.post(url, headers=headers, json=payload)
    
    if response.status_code in [200, 201]:
        return response.json()
    else:
        raise Exception(f"Baserow API error: {response.status_code} - {response.text}")


def sync_to_baserow(api_token: str, table_id: str, analysis: dict, project_name: str):
    """Sync all scenes to Baserow."""
    print(f"🔄 Syncing to Baserow (Project: {project_name})...", flush=True)
    
    # Get scenes from analysis
    scenes = analysis.get("shots", analysis.get("scenes", []))
    
    if not scenes:
        raise ValueError("No scenes found in analysis")
    
    # Prepare rows
    rows = []
    for scene in scenes:
        scene_id = scene.get("shot_id", scene.get("id", "?"))
        time_range = scene.get("time_range", "")
        
        image_prompt = (
            scene.get("nanobanan_prompt") or 
            scene.get("nanobanan_image_prompt") or 
            ""
        )
        
        video_prompt = (
            scene.get("veo_prompt") or 
            scene.get("veo_video_prompt") or 
            ""
        )
        
        row = {
            "Project Name": project_name,
            "scene": f"Scene {scene_id} - {time_range}".strip(" -"),
            "start_image_prompt": image_prompt,
            "video_prompt": video_prompt
        }
        
        rows.append(row)
    
    # Create rows in Baserow
    result = create_batch_rows(api_token, table_id, rows)
    
    created_count = len(result.get("items", []))
    print(f"✅ Successfully synced {created_count} scenes to Baserow!", flush=True)
    
    return created_count


# ============================================================================
# Main Entry Point
# ============================================================================

def main():
    parser = argparse.ArgumentParser(
        description="Sync scene prompts to Baserow.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Example usage:
  python baserow_sync.py analysis.json
  python baserow_sync.py analysis.json --project "My Clone Project"

Setup:
  Add to .agent/.env:
    BASEROW_API_TOKEN=your_token_here
    BASEROW_TABLE_ID=123
        """
    )
    
    parser.add_argument(
        "analysis_json",
        type=str,
        help="Path to the analysis JSON file"
    )
    
    parser.add_argument(
        "--project", "-p",
        type=str,
        default="Antigravity Clone 01",
        help="Project name for the records"
    )
    
    args = parser.parse_args()
    
    try:
        # Load environment
        api_token, table_id = load_env()
        print(f"🔑 Baserow credentials loaded (Table ID: {table_id})", flush=True)
        
        # Load analysis
        analysis = load_analysis(Path(args.analysis_json))
        
        # Get scene count
        scenes = analysis.get("shots", analysis.get("scenes", []))
        print(f"📊 Found {len(scenes)} scenes to sync", flush=True)
        
        # Sync to Baserow
        count = sync_to_baserow(api_token, table_id, analysis, args.project)
        
        print(f"\n🎉 COMPLETE! {count} scenes logged to Baserow.", flush=True)
        
    except FileNotFoundError as e:
        print(f"❌ File Error: {e}", file=sys.stderr)
        sys.exit(1)
    except ValueError as e:
        print(f"❌ Config Error: {e}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"❌ Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
