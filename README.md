# AI Job Portal

A full-stack starter project for an AI-assisted job portal.

## Included
- Next.js frontend dashboard
- FastAPI backend
- PostgreSQL via Docker Compose
- Resume PDF upload and basic text extraction
- Profile and skill-based job matching
- Job listings and application tracking
- Daily application cap (default 100)
- Admin API endpoints

## Important integration note
This project does **not** bypass CAPTCHA, OTP, login protections, or platform restrictions. Naukri, LinkedIn, Indeed and Foundit do not provide a universal public API that permits unrestricted automatic applications. The included application engine records applications and supports approved integrations; actual submission must be connected to each platform's permitted API/partner workflow or the employer's own supported application endpoint. Never share passwords or OTPs with the portal.

## Run locally
1. Install Docker Desktop and Node.js 20+.
2. Copy `.env.example` to `.env` and change the secrets.
3. Run `docker compose up --build`.
4. Open frontend at http://localhost:3000 and API docs at http://localhost:8000/docs.

The demo starts with sample jobs. Configure an AI provider key to enable an external LLM; basic matching works without one.
