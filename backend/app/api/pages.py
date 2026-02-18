"""
Frontend page routes (Jinja2 templates).
"""
from pathlib import Path
from fastapi import APIRouter, Request, Depends
from fastapi.templating import Jinja2Templates
from typing import Optional

from app.models.user import User
from app.dependencies import get_current_user_optional

# Templates directory
TEMPLATES_DIR = Path(__file__).parent.parent.parent.parent / "frontend" / "templates"
templates = Jinja2Templates(directory=str(TEMPLATES_DIR))

router = APIRouter()


def get_template_context(request: Request, user: Optional[User] = None) -> dict:
    """Base context for all templates."""
    return {
        "request": request,
        "user": user,
    }


@router.get("/")
def home(
    request: Request,
    user: Optional[User] = Depends(get_current_user_optional),
):
    """Home page."""
    context = get_template_context(request, user)
    return templates.TemplateResponse("pages/home.html", context)


@router.get("/login")
def login_page(request: Request):
    """Login page."""
    context = get_template_context(request)
    return templates.TemplateResponse("pages/login.html", context)


@router.get("/devices")
def devices_page(
    request: Request,
    user: Optional[User] = Depends(get_current_user_optional),
):
    """Devices page."""
    context = get_template_context(request, user)
    return templates.TemplateResponse("pages/devices.html", context)


@router.get("/users")
def users_page(
    request: Request,
    user: Optional[User] = Depends(get_current_user_optional),
):
    """Users page."""
    context = get_template_context(request, user)
    return templates.TemplateResponse("pages/users.html", context)


@router.get("/logs")
def logs_page(
    request: Request,
    user: Optional[User] = Depends(get_current_user_optional),
):
    """Logs page."""
    context = get_template_context(request, user)
    return templates.TemplateResponse("pages/logs.html", context)
