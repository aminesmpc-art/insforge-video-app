"""
Video analysis endpoints - Core SaaS feature.

Handles video upload, processing, and AI prompt extraction.
"""

import json
import re
import time
import uuid
from datetime import datetime
from typing import Optional
from pathlib import Path
import tempfile
import os

from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, BackgroundTasks, Header, status
from pydantic import BaseModel
from supabase import create_client, Client

from google import genai
from google.genai import types

from app.config import get_settings

router = APIRouter()
settings = get_settings()


# ============================================================================
# AI Configuration
# ============================================================================

SYSTEM_INSTRUCTION = """You are an expert Film Director and Visual Engineer.
Your specific goal is to reverse-engineer video footage into two distinct prompt streams:
1. 'Nano Banana Pro' (Static Image Generation): Focus on texture, lighting, lens, 8k detail.
2. 'Veo 3.1' (Video Dynamics): Focus on physics, gravity, wind, and camera movement."""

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

SAFETY_SETTINGS = [
    types.SafetySetting(category="HARM_CATEGORY_HARASSMENT", threshold="BLOCK_NONE"),
    types.SafetySetting(category="HARM_CATEGORY_HATE_SPEECH", threshold="BLOCK_NONE"),
    types.SafetySetting(category="HARM_CATEGORY_SEXUALLY_EXPLICIT", threshold="BLOCK_NONE"),
    types.SafetySetting(category="HARM_CATEGORY_DANGEROUS_CONTENT", threshold="BLOCK_NONE"),
]


# ============================================================================
# Schemas
# ============================================================================

class Shot(BaseModel):
    shot_id: int
    time_range: str
    nanobanan_prompt: str
    veo_prompt: str


class AnalysisResult(BaseModel):
    id: str
    video_concept: str
    shots: list[Shot]
    created_at: str
    status: str


class VideoJob(BaseModel):
    job_id: str
    status: str  # pending, processing, completed, failed
    message: str
    result: Optional[AnalysisResult] = None


class CreditsResponse(BaseModel):
    credits: int
    plan: str


# ============================================================================
# Dependencies
# ============================================================================

def get_supabase() -> Client:
    """Get Supabase client with service key for backend operations."""
    return create_client(settings.supabase_url, settings.supabase_service_key)


def get_gemini_client():
    """Get Gemini AI client."""
    return genai.Client(api_key=settings.gemini_api_key)


async def get_current_user_id(authorization: str = Header(...)) -> str:
    """Extract user ID from Supabase JWT token."""
    if not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Invalid authorization header")
    
    token = authorization.replace("Bearer ", "")
    supabase = create_client(settings.supabase_url, settings.supabase_anon_key)
    
    try:
        user = supabase.auth.get_user(token)
        if user is None or user.user is None:
            raise HTTPException(status_code=401, detail="Invalid token")
        return user.user.id
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid or expired token")


# ============================================================================
# Helper Functions
# ============================================================================

def clean_json_response(text: str) -> str:
    """Remove markdown code fencing from the response."""
    pattern = r'^```(?:json)?\s*\n?(.*?)\n?```\s*$'
    match = re.match(pattern, text.strip(), re.DOTALL | re.IGNORECASE)
    if match:
        return match.group(1).strip()
    text = re.sub(r'^```(?:json)?\s*\n?', '', text.strip())
    text = re.sub(r'\n?```\s*$', '', text)
    return text.strip()


def validate_analysis(data: dict) -> dict:
    """Validate the analysis JSON structure."""
    if "shots" not in data:
        raise ValueError("Missing 'shots' field")
    if not isinstance(data["shots"], list):
        raise ValueError("'shots' must be a list")
    
    for shot in data["shots"]:
        required = ["shot_id", "time_range", "nanobanan_prompt", "veo_prompt"]
        for field in required:
            if field not in shot:
                raise ValueError(f"Shot missing required field: {field}")
    
    return data


async def process_video_analysis(
    job_id: str,
    video_path: str,
    user_id: str,
    supabase: Client,
    gemini: genai.Client
):
    """Background task to process video analysis."""
    try:
        # Update job status
        supabase.table("analysis_jobs").update({
            "status": "processing"
        }).eq("id", job_id).execute()
        
        # Upload video to Gemini
        uploaded_file = gemini.files.upload(file=Path(video_path))
        
        # Wait for processing
        max_retries = 120
        for _ in range(max_retries):
            file_status = gemini.files.get(name=uploaded_file.name)
            state = file_status.state.name if hasattr(file_status.state, 'name') else str(file_status.state)
            
            if state == "ACTIVE":
                break
            elif state == "FAILED":
                raise RuntimeError("Video processing failed on Gemini")
            time.sleep(2)
        
        # Run analysis
        response = gemini.models.generate_content(
            model="gemini-2.5-flash-preview-05-20",
            contents=[file_status, DEEP_ANALYSIS_PROMPT],
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM_INSTRUCTION,
                temperature=0.7,
                max_output_tokens=8192,
                safety_settings=SAFETY_SETTINGS,
            )
        )
        
        # Parse result
        clean_json = clean_json_response(response.text)
        analysis_data = json.loads(clean_json)
        validate_analysis(analysis_data)
        
        # Save result
        supabase.table("analysis_jobs").update({
            "status": "completed",
            "result": analysis_data,
            "completed_at": datetime.utcnow().isoformat()
        }).eq("id", job_id).execute()
        
        # Deduct credit
        supabase.rpc("decrement_credits", {"user_id": user_id}).execute()
        
        # Clean up temp file
        if os.path.exists(video_path):
            os.remove(video_path)

        # Clean up Gemini file
        try:
            gemini.files.delete(name=uploaded_file.name)
        except:
            pass
            
    except Exception as e:
        # Mark job as failed
        supabase.table("analysis_jobs").update({
            "status": "failed",
            "error": str(e)
        }).eq("id", job_id).execute()
        
        # Clean up
        if os.path.exists(video_path):
            os.remove(video_path)


# ============================================================================
# Endpoints
# ============================================================================

@router.post("/analyze", response_model=VideoJob)
async def analyze_video(
    background_tasks: BackgroundTasks,
    video: UploadFile = File(...),
    user_id: str = Depends(get_current_user_id),
    supabase: Client = Depends(get_supabase),
    gemini: genai.Client = Depends(get_gemini_client),
):
    """
    Upload and analyze a video to extract cinematic prompts.
    
    Costs 1 credit per analysis. Returns a job ID for polling.
    """
    # Check credits
    profile = supabase.table("profiles").select("credits").eq("id", user_id).single().execute()
    
    if profile.data is None or profile.data.get("credits", 0) < 1:
        raise HTTPException(
            status_code=status.HTTP_402_PAYMENT_REQUIRED,
            detail="Insufficient credits. Please purchase more credits to continue."
        )
    
    # Validate file type
    if video.content_type not in settings.allowed_video_types:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid file type. Allowed: {settings.allowed_video_types}"
        )
    
    # Save to temp file
    job_id = str(uuid.uuid4())
    temp_dir = tempfile.gettempdir()
    video_path = os.path.join(temp_dir, f"{job_id}_{video.filename}")
    
    with open(video_path, "wb") as f:
        content = await video.read()
        
        # Check size
        size_mb = len(content) / (1024 * 1024)
        if size_mb > settings.max_video_size_mb:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Video too large. Max size: {settings.max_video_size_mb}MB"
            )
        
        f.write(content)
    
    # Create job record
    supabase.table("analysis_jobs").insert({
        "id": job_id,
        "user_id": user_id,
        "filename": video.filename,
        "status": "pending",
        "created_at": datetime.utcnow().isoformat()
    }).execute()
    
    # Start background processing
    background_tasks.add_task(
        process_video_analysis,
        job_id,
        video_path,
        user_id,
        supabase,
        gemini
    )
    
    return VideoJob(
        job_id=job_id,
        status="pending",
        message="Video analysis started. Poll /api/videos/jobs/{job_id} for status."
    )


@router.get("/jobs/{job_id}", response_model=VideoJob)
async def get_job_status(
    job_id: str,
    user_id: str = Depends(get_current_user_id),
    supabase: Client = Depends(get_supabase),
):
    """Get the status of a video analysis job."""
    job = supabase.table("analysis_jobs").select("*").eq("id", job_id).eq("user_id", user_id).single().execute()
    
    if job.data is None:
        raise HTTPException(status_code=404, detail="Job not found")
    
    result = None
    if job.data.get("status") == "completed" and job.data.get("result"):
        result = AnalysisResult(
            id=job_id,
            video_concept=job.data["result"].get("video_concept", ""),
            shots=[Shot(**s) for s in job.data["result"].get("shots", [])],
            created_at=job.data.get("created_at", ""),
            status="completed"
        )
    
    return VideoJob(
        job_id=job_id,
        status=job.data.get("status", "unknown"),
        message=job.data.get("error", ""),
        result=result
    )


@router.get("/history")
async def get_analysis_history(
    user_id: str = Depends(get_current_user_id),
    supabase: Client = Depends(get_supabase),
    limit: int = 20,
    offset: int = 0,
):
    """Get user's analysis history."""
    jobs = supabase.table("analysis_jobs").select(
        "id, filename, status, created_at, completed_at"
    ).eq("user_id", user_id).order(
        "created_at", desc=True
    ).range(offset, offset + limit - 1).execute()
    
    return {
        "analyses": jobs.data,
        "limit": limit,
        "offset": offset
    }


@router.get("/credits", response_model=CreditsResponse)
async def get_credits(
    user_id: str = Depends(get_current_user_id),
    supabase: Client = Depends(get_supabase),
):
    """Get current user's credit balance."""
    profile = supabase.table("profiles").select("credits, plan").eq("id", user_id).single().execute()
    
    if profile.data is None:
        raise HTTPException(status_code=404, detail="Profile not found")
    
    return CreditsResponse(
        credits=profile.data.get("credits", 0),
        plan=profile.data.get("plan", "free")
    )
