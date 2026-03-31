from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.responses import HTMLResponse, RedirectResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.exceptions import RequestValidationError
from sqlalchemy.orm import Session
from pathlib import Path
from app.database import init_db, get_db, SessionLocal
from app.models import User
from app.routers import auth, dashboard, meetings, agenda, todos, shopping, sms
from jinja2 import Environment, FileSystemLoader

# Initialize database
init_db()

app = FastAPI(title="Family Meeting Manager")

# Load Jinja2 templates
TEMPLATES_DIR = Path(__file__).parent / "templates"
env = Environment(loader=FileSystemLoader(TEMPLATES_DIR))

# Include routers
app.include_router(auth.router)
app.include_router(dashboard.router)
app.include_router(meetings.router)
app.include_router(agenda.router)
app.include_router(todos.router)
app.include_router(shopping.router)
app.include_router(sms.router)

@app.get("/login", response_class=HTMLResponse)
async def login_page():
    """Show login page."""
    template = env.get_template("login.html")
    return template.render()

@app.get("/", response_class=HTMLResponse)
async def redirect_to_dashboard():
    """Redirect to dashboard."""
    try:
        return RedirectResponse(url="/dashboard", status_code=302)
    except:
        return RedirectResponse(url="/login", status_code=302)

@app.get("/health")
async def health():
    """Health check endpoint."""
    return {"status": "ok"}

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request, exc):
    """Handle validation errors."""
    return HTMLResponse(
        f"<h1>Error</h1><p>{str(exc)}</p>",
        status_code=422
    )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
