#!/usr/bin/env python3
"""
Export analysis to CSV for Airtable import.
"""

import json
import csv
import sys
from pathlib import Path


def export_to_csv(analysis_path: str, output_path: str, project_name: str = "Antigravity Clone 01"):
    """Export analysis JSON to CSV format."""
    
    # Load analysis
    with open(analysis_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    # Get scenes
    scenes = data.get('shots', data.get('scenes', []))
    
    if not scenes:
        print("❌ No scenes found in analysis")
        return
    
    # Write CSV
    with open(output_path, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        
        # Header
        writer.writerow([
            'Project Name',
            'scene', 
            'start_image_prompt',
            'video_prompt'
        ])
        
        # Rows
        for scene in scenes:
            scene_id = scene.get('shot_id', scene.get('id', '?'))
            time_range = scene.get('time_range', '')
            
            image_prompt = (
                scene.get('nanobanan_prompt') or 
                scene.get('nanobanan_image_prompt') or 
                ''
            )
            
            video_prompt = (
                scene.get('veo_prompt') or 
                scene.get('veo_video_prompt') or 
                ''
            )
            
            writer.writerow([
                project_name,
                f"Scene {scene_id} - {time_range}",
                image_prompt,
                video_prompt
            ])
    
    print(f"✅ Exported {len(scenes)} scenes to {output_path}")


if __name__ == "__main__":
    export_to_csv(
        "outputs/analysis.json",
        "outputs/scenes.csv",
        "Antigravity Clone 01"
    )
