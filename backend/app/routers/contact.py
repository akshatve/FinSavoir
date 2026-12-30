from fastapi import APIRouter, BackgroundTasks, HTTPException, Request
from app.schemas.user import ContactMessage
from app.core.email import send_contact_form_notification
from app.config import settings
import json
import os
import time
from datetime import datetime

router = APIRouter(prefix="/contact", tags=["Contact"])

ADMIN_EMAIL = getattr(settings, "ADMIN_EMAIL", settings.MAIL_USERNAME) or settings.MAIL_USERNAME
CONTACT_LOG = "contact_messages.json"

# Rate limit: each visitor can send 5 messages per hour
MAX_MESSAGES = 5
WINDOW_SECONDS = 60 * 60
_recent_messages = {}  # visitor IP -> times of their recent messages (resets on restart)


@router.post("/submit")
async def submit_contact(
    payload: ContactMessage,
    request: Request,
    background_tasks: BackgroundTasks
):
    # 1. Refuse visitors who have sent too many messages
    if _is_rate_limited(_get_visitor_ip(request)):
        raise HTTPException(status_code=429, detail="Too many messages. Please try again later.")

    # 2. Log message to JSON file (never lose a lead)
    _log_contact_message(payload)
    
    # 3. Send notification email to admin in background
    background_tasks.add_task(
        send_contact_form_notification,
        ADMIN_EMAIL,
        payload.name,
        payload.email,
        payload.subject,
        payload.message
    )
    
    return {"message": "Message received. We'll get back to you shortly."}


def _get_visitor_ip(request: Request):
    # The site is behind Cloudflare, so request.client is the proxy, not the visitor.
    # Cloudflare puts the visitor's address in this header and overwrites any fake one.
    return request.headers.get("CF-Connecting-IP") or request.client.host


def _is_rate_limited(ip: str):
    now = time.time()

    # Forget messages older than the window
    for key in list(_recent_messages):
        _recent_messages[key] = [t for t in _recent_messages[key] if now - t < WINDOW_SECONDS]
        if not _recent_messages[key]:
            del _recent_messages[key]

    if len(_recent_messages.get(ip, [])) >= MAX_MESSAGES:
        return True

    _recent_messages.setdefault(ip, []).append(now)
    return False


def _log_contact_message(payload: ContactMessage):
    messages = []
    if os.path.exists(CONTACT_LOG):
        try:
            with open(CONTACT_LOG, "r") as f:
                messages = json.load(f)
        except Exception:
            messages = []
    
    messages.append({
        "name": payload.name,
        "email": payload.email,
        "subject": payload.subject,
        "message": payload.message,
        "received_at": datetime.utcnow().isoformat()
    })
    
    with open(CONTACT_LOG, "w") as f:
        json.dump(messages, f, indent=2)