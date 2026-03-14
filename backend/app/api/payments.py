"""
Payment endpoints using Stripe.

Handles checkout sessions, webhooks, and credit purchases.
"""

import stripe
from fastapi import APIRouter, Depends, HTTPException, Request, Header
from pydantic import BaseModel
from supabase import create_client, Client

from app.config import get_settings
from app.api.videos import get_current_user_id

router = APIRouter()
settings = get_settings()

# Initialize Stripe
stripe.api_key = settings.stripe_secret_key


# ============================================================================
# Schemas
# ============================================================================

class CheckoutRequest(BaseModel):
    plan: str  # "starter" or "pro"
    success_url: str
    cancel_url: str


class CheckoutResponse(BaseModel):
    checkout_url: str
    session_id: str


class PricingPlan(BaseModel):
    name: str
    price: int  # cents
    credits: int
    features: list[str]


# ============================================================================
# Dependencies
# ============================================================================

def get_supabase() -> Client:
    """Get Supabase client."""
    return create_client(settings.supabase_url, settings.supabase_service_key)


# ============================================================================
# Endpoints
# ============================================================================

@router.get("/plans")
async def get_pricing_plans():
    """Get available pricing plans."""
    return {
        "plans": [
            {
                "id": "free",
                "name": "Free Trial",
                "price": 0,
                "credits": settings.free_credits,
                "features": [
                    f"{settings.free_credits} video analyses",
                    "Basic prompt extraction",
                    "JSON export"
                ]
            },
            {
                "id": "starter",
                "name": "Starter",
                "price": 1900,  # $19.00
                "credits": settings.starter_credits,
                "features": [
                    f"{settings.starter_credits} video analyses",
                    "Priority processing",
                    "JSON & CSV export",
                    "Email support"
                ]
            },
            {
                "id": "pro",
                "name": "Pro",
                "price": 4900,  # $49.00
                "credits": settings.pro_credits,
                "features": [
                    f"{settings.pro_credits} video analyses",
                    "Fastest processing",
                    "All export formats",
                    "API access",
                    "Priority support"
                ]
            }
        ]
    }


@router.post("/checkout", response_model=CheckoutResponse)
async def create_checkout_session(
    request: CheckoutRequest,
    user_id: str = Depends(get_current_user_id),
    supabase: Client = Depends(get_supabase),
):
    """
    Create a Stripe checkout session for purchasing credits.
    """
    # Get price ID based on plan
    if request.plan == "starter":
        price_id = settings.stripe_price_id_starter
        credits = settings.starter_credits
    elif request.plan == "pro":
        price_id = settings.stripe_price_id_pro
        credits = settings.pro_credits
    else:
        raise HTTPException(status_code=400, detail="Invalid plan")
    
    if not price_id:
        raise HTTPException(status_code=500, detail="Pricing not configured")
    
    # Get user email
    profile = supabase.table("profiles").select("email").eq("id", user_id).single().execute()
    email = profile.data.get("email") if profile.data else None
    
    try:
        # Create Stripe checkout session
        session = stripe.checkout.Session.create(
            mode="payment",
            customer_email=email,
            line_items=[{
                "price": price_id,
                "quantity": 1,
            }],
            success_url=request.success_url + "?session_id={CHECKOUT_SESSION_ID}",
            cancel_url=request.cancel_url,
            metadata={
                "user_id": user_id,
                "plan": request.plan,
                "credits": str(credits)
            }
        )
        
        return CheckoutResponse(
            checkout_url=session.url,
            session_id=session.id
        )
        
    except stripe.error.StripeError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/webhook")
async def stripe_webhook(request: Request):
    """
    Handle Stripe webhook events.
    
    Called by Stripe when payment events occur.
    """
    payload = await request.body()
    sig_header = request.headers.get("stripe-signature")
    
    try:
        event = stripe.Webhook.construct_event(
            payload, sig_header, settings.stripe_webhook_secret
        )
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid payload")
    except stripe.error.SignatureVerificationError:
        raise HTTPException(status_code=400, detail="Invalid signature")
    
    # Handle the event
    if event["type"] == "checkout.session.completed":
        session = event["data"]["object"]
        
        user_id = session["metadata"].get("user_id")
        credits = int(session["metadata"].get("credits", 0))
        plan = session["metadata"].get("plan", "starter")
        
        if user_id and credits > 0:
            supabase = get_supabase()
            
            # Add credits to user
            supabase.rpc("add_credits", {
                "user_id": user_id,
                "amount": credits
            }).execute()
            
            # Update plan
            supabase.table("profiles").update({
                "plan": plan
            }).eq("id", user_id).execute()
            
            # Log transaction
            supabase.table("transactions").insert({
                "user_id": user_id,
                "stripe_session_id": session["id"],
                "amount": session["amount_total"],
                "credits": credits,
                "plan": plan
            }).execute()
    
    return {"status": "success"}


@router.get("/transactions")
async def get_transactions(
    user_id: str = Depends(get_current_user_id),
    supabase: Client = Depends(get_supabase),
):
    """Get user's transaction history."""
    transactions = supabase.table("transactions").select(
        "*"
    ).eq("user_id", user_id).order(
        "created_at", desc=True
    ).execute()
    
    return {"transactions": transactions.data}
