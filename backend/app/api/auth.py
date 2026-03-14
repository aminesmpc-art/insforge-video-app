"""
Authentication endpoints using Supabase Auth.
"""

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, EmailStr
from supabase import create_client, Client

from app.config import get_settings

router = APIRouter()
settings = get_settings()


def get_supabase() -> Client:
    """Get Supabase client."""
    return create_client(settings.supabase_url, settings.supabase_anon_key)


# ============================================================================
# Schemas
# ============================================================================

class SignUpRequest(BaseModel):
    email: EmailStr
    password: str


class SignInRequest(BaseModel):
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user_id: str
    email: str


class UserProfile(BaseModel):
    id: str
    email: str
    credits: int
    plan: str


# ============================================================================
# Endpoints
# ============================================================================

@router.post("/signup", response_model=TokenResponse)
async def sign_up(request: SignUpRequest, supabase: Client = Depends(get_supabase)):
    """
    Create a new user account.
    
    New users get 3 free credits to try the service.
    """
    try:
        # Sign up with Supabase Auth
        response = supabase.auth.sign_up({
            "email": request.email,
            "password": request.password,
        })
        
        if response.user is None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Failed to create account. Email may already be in use."
            )
        
        # Initialize user profile with free credits
        supabase.table("profiles").insert({
            "id": response.user.id,
            "email": request.email,
            "credits": settings.free_credits,
            "plan": "free"
        }).execute()
        
        return TokenResponse(
            access_token=response.session.access_token,
            user_id=response.user.id,
            email=request.email
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.post("/signin", response_model=TokenResponse)
async def sign_in(request: SignInRequest, supabase: Client = Depends(get_supabase)):
    """Sign in with email and password."""
    try:
        response = supabase.auth.sign_in_with_password({
            "email": request.email,
            "password": request.password,
        })
        
        if response.user is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid credentials"
            )
        
        return TokenResponse(
            access_token=response.session.access_token,
            user_id=response.user.id,
            email=request.email
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials"
        )


@router.post("/signout")
async def sign_out(supabase: Client = Depends(get_supabase)):
    """Sign out current user."""
    supabase.auth.sign_out()
    return {"message": "Signed out successfully"}


@router.get("/me", response_model=UserProfile)
async def get_current_user(
    supabase: Client = Depends(get_supabase)
):
    """Get current user profile."""
    user = supabase.auth.get_user()
    
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated"
        )
    
    # Get profile with credits
    profile = supabase.table("profiles").select("*").eq(
        "id", user.user.id
    ).single().execute()
    
    return UserProfile(
        id=user.user.id,
        email=user.user.email,
        credits=profile.data.get("credits", 0),
        plan=profile.data.get("plan", "free")
    )
