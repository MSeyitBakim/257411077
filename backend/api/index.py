"""Vercel entrypoint (set the Vercel project's root directory to `backend`)."""

from app.main import create_app

app = create_app()
