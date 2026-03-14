#!/usr/bin/env python3
"""
Airtable Sync - Log scene prompts to Airtable

Syncs the generated prompts from analysis.json to an Airtable "Scenes" table.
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

AIRTABLE_API_URL = "https://api.airtable.com/v0"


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
    
    api_key = os.getenv("AIRTABLE_API_KEY")
    base_id = os.getenv("AIRTABLE_BASE_ID")
    
    if not api_key:
        raise ValueError("AIRTABLE_API_KEY not found in .env")
    if not base_id:
        raise ValueError("AIRTABLE_BASE_ID not found in .env")
    
    return api_key, base_id


def load_analysis(analysis_path: Path) -> dict:
    """Load the analysis JSON file."""
    print(f"📄 Loading analysis: {analysis_path.name}", flush=True)
    
    if not analysis_path.exists():
        raise FileNotFoundError(f"Analysis file not found: {analysis_path}")
    
    with open(analysis_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    return data


def create_airtable_record(api_key: str, base_id: str, table_name: str, fields: dict) -> dict:
    """Create a record in Airtable."""
    url = f"{AIRTABLE_API_URL}/{base_id}/{table_name}"
    
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    
    payload = {
        "fields": fields
    }
    
    response = requests.post(url, headers=headers, json=payload)
    
    if response.status_code == 200 or response.status_code == 201:
        return response.json()
    else:
        raise Exception(f"Airtable API error: {response.status_code} - {response.text}")


def create_batch_records(api_key: str, base_id: str, table_name: str, records: list) -> dict:
    """Create multiple records in Airtable (max 10 per batch)."""
    url = f"{AIRTABLE_API_URL}/{base_id}/{table_name}"
    
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    
    # Airtable allows max 10 records per batch
    all_created = []
    
    for i in range(0, len(records), 10):
        batch = records[i:i+10]
        payload = {
            "records": [{"fields": r} for r in batch]
        }
        
        response = requests.post(url, headers=headers, json=payload)
        
        if response.status_code == 200 or response.status_code == 201:
            result = response.json()
            all_created.extend(result.get("records", []))
        else:
            raise Exception(f"Airtable API error: {response.status_code} - {response.text}")
    
    return {"records": all_created}


def sync_to_airtable(api_key: str, base_id: str, analysis: dict, project_name: str):
    """Sync all scenes to Airtable."""
    print(f"🔄 Syncing to Airtable (Project: {project_name})...", flush=True)
    
    table_name = "Scenes"
    
    # Get scenes from analysis (handle both formats)
    scenes = analysis.get("shots", analysis.get("scenes", []))
    
    if not scenes:
        raise ValueError("No scenes found in analysis")
    
    # Prepare records
    records = []
    for scene in scenes:
        # Handle different field names from different analysis formats
        scene_id = scene.get("shot_id", scene.get("id", "Unknown"))
        time_range = scene.get("time_range", "")
        
        # Image prompt (multiple possible field names)
        image_prompt = (
            scene.get("nanobanan_prompt") or 
            scene.get("nanobanan_image_prompt") or 
            scene.get("start_image_prompt", "")
        )
        
        # Video prompt (multiple possible field names)
        video_prompt = (
            scene.get("veo_prompt") or 
            scene.get("veo_video_prompt") or 
            scene.get("video_prompt", "")
        )
        
        record = {
            "Project Name": project_name,
            "scene": f"Scene {scene_id} - {time_range}".strip(" -"),
            "start_image_prompt": image_prompt,
            "video_prompt": video_prompt
        }
        
        records.append(record)
    
    # Create records in Airtable
    result = create_batch_records(api_key, base_id, table_name, records)
    
    created_count = len(result.get("records", []))
    print(f"✅ Successfully synced {created_count} scenes to Airtable!", flush=True)
    
    return created_count


# ============================================================================
# Main Entry Point
# ============================================================================

def main():
    parser = argparse.ArgumentParser(
        description="Sync scene prompts to Airtable.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Example usage:
  python airtable_sync.py analysis.json
  python airtable_sync.py analysis.json --project "My Clone Project"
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
        help="Project name for the records (default: 'Antigravity Clone 01')"
    )
    
    args = parser.parse_args()
    
    try:
        # Load environment
        api_key, base_id = load_env()
        print(f"🔑 Airtable credentials loaded", flush=True)
        
        # Load analysis
        analysis = load_analysis(Path(args.analysis_json))
        
        # Get scene count
        scenes = analysis.get("shots", analysis.get("scenes", []))
        print(f"📊 Found {len(scenes)} scenes to sync", flush=True)
        
        # Sync to Airtable
        count = sync_to_airtable(api_key, base_id, analysis, args.project)
        
        print(f"\n🎉 COMPLETE! {count} scenes logged to Airtable.", flush=True)
        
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
