# PromptExtractor SaaS

AI-powered video prompt extraction for image and video generation tools.

## Architecture

```
frontend/          Next.js 14 (SEO-optimized)
backend/           FastAPI (Python)
supabase/          Database schema & auth
```

## Quick Start

### 1. Supabase Setup

1. Create a project at [supabase.com](https://supabase.com)
2. Run the schema from `supabase/schema.sql` in the SQL Editor
3. Copy your project URL and keys

### 2. Stripe Setup

1. Create products at [dashboard.stripe.com/products](https://dashboard.stripe.com/products):
   - **Starter**: $19 one-time
   - **Pro**: $49 one-time
2. Copy the Price IDs for each product
3. Set up webhook endpoint: `https://your-api.com/api/payments/webhook`
   - Events: `checkout.session.completed`

### 3. Backend

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate  # Windows
# source .venv/bin/activate  # Mac/Linux

pip install -r requirements.txt

# Copy and fill environment variables
cp .env.example .env

# Run locally
uvicorn app.main:app --reload
```

### 4. Frontend

```bash
cd frontend
npm install

# Copy and fill environment variables
cp .env.example .env.local

# Run locally
npm run dev
```

## Deployment

### Backend (Railway)

1. Connect your GitHub repo to [Railway](https://railway.app)
2. Set environment variables from `.env.example`
3. Railway auto-detects Python and deploys

### Frontend (Vercel)

1. Connect your GitHub repo to [Vercel](https://vercel.com)
2. Set root directory to `frontend`
3. Add environment variables
4. Deploy

### Environment Variables Checklist

**Backend:**
- [ ] SUPABASE_URL
- [ ] SUPABASE_ANON_KEY
- [ ] SUPABASE_SERVICE_KEY
- [ ] GEMINI_API_KEY
- [ ] STRIPE_SECRET_KEY
- [ ] STRIPE_WEBHOOK_SECRET
- [ ] STRIPE_PRICE_ID_STARTER
- [ ] STRIPE_PRICE_ID_PRO

**Frontend:**
- [ ] NEXT_PUBLIC_API_URL
- [ ] NEXT_PUBLIC_SUPABASE_URL
- [ ] NEXT_PUBLIC_SUPABASE_ANON_KEY

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/auth/signup` | Create account |
| POST | `/api/auth/signin` | Login |
| GET | `/api/auth/me` | Get profile |
| POST | `/api/videos/analyze` | Upload & analyze video |
| GET | `/api/videos/jobs/{id}` | Get job status |
| GET | `/api/videos/history` | Get analysis history |
| GET | `/api/videos/credits` | Get credit balance |
| GET | `/api/payments/plans` | Get pricing plans |
| POST | `/api/payments/checkout` | Create Stripe checkout |
| POST | `/api/payments/webhook` | Stripe webhook |

## Tech Stack

- **Frontend**: Next.js 14, TypeScript, Tailwind CSS
- **Backend**: FastAPI, Python 3.11+
- **Database**: PostgreSQL (Supabase)
- **Auth**: Supabase Auth
- **Payments**: Stripe
- **AI**: Google Gemini 2.5 Flash
- **Hosting**: Vercel + Railway
