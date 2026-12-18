"""
Netflix Attack Endpoints API
FastAPI endpoints for running attacks via HTTP.
"""
import sys
from pathlib import Path
from fastapi import APIRouter, BackgroundTasks
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
from typing import Optional
import time

# Ensure project root is on path (Railway cwd = backend/)
_project_root = Path(__file__).parent.parent
if str(_project_root) not in sys.path:
    sys.path.insert(0, str(_project_root))

from attacks.orchestrator import AttackOrchestrator
from attacks.automation import AttackAutomation

try:
    from backend.attack_dashboard import generate_dashboard_html
except ImportError:
    from attack_dashboard import generate_dashboard_html

router = APIRouter(prefix="/api/attack", tags=["attack"])

# Global orchestrator instance
orchestrator = AttackOrchestrator()
automation = AttackAutomation()

# Attack history
attack_history = []


class AttackRequest(BaseModel):
    """Request to run attack."""
    type: str = "full"  # full, quick, credential, xss, oauth, fuzz
    credentials: Optional[list] = None  # Optional custom credentials


class AttackResponse(BaseModel):
    """Attack response."""
    status: str
    attack_id: str
    type: str
    timestamp: float
    results: dict


@router.post("/run", response_model=AttackResponse)
async def run_attack(request: AttackRequest, background_tasks: BackgroundTasks):
    """
    Run attack pipeline.
    
    Types:
    - full: Run all 4 attack vectors
    - quick: Quick credential stuffing only
    - credential: Credential stuffing only
    - xss: XSS cookie theft only
    - oauth: OAuth fake app only
    - fuzz: API fuzzing only
    """
    attack_id = f"attack_{int(time.time())}"
    
    if request.type == "full":
        results = orchestrator.run_full_attack()
    elif request.type == "quick":
        results = automation.run_quick_attack()
    elif request.type == "credential":
        from attacks.credential_stuffer import CredentialStuffer
        stuffer = CredentialStuffer()
        creds = request.credentials or [("test@example.com", "Password123!")]
        results = stuffer.stuff_credentials(creds, use_variants=True)
    elif request.type == "xss":
        from attacks.xss_cookie_stealer import XSSCookieStealer
        stealer = XSSCookieStealer()
        results = stealer.test_payloads()
    elif request.type == "oauth":
        from attacks.oauth_fake_app import OAuthFakeApp
        oauth = OAuthFakeApp()
        auth_url = oauth.generate_oauth_url()
        token = oauth.simulate_token_exchange("api_auth_code")
        results = {"auth_url": auth_url, "token": token}
    elif request.type == "fuzz":
        from attacks.api_fuzzer import APIFuzzer
        fuzzer = APIFuzzer()
        results = fuzzer.fuzz_all()
    else:
        results = {"error": "Invalid attack type"}
    
    # Store in history
    attack_record = {
        "id": attack_id,
        "type": request.type,
        "timestamp": time.time(),
        "results": results,
    }
    attack_history.append(attack_record)
    
    return AttackResponse(
        status="success",
        attack_id=attack_id,
        type=request.type,
        timestamp=time.time(),
        results=results,
    )


@router.get("/status")
async def get_attack_status():
    """Get current attack status and statistics."""
    stats = automation.get_stats()
    
    return {
        "total_attacks": len(attack_history),
        "last_attack": attack_history[-1] if attack_history else None,
        "automation_stats": stats,
        "inventory": {
            "cookies": len(orchestrator.inventory["cookies"]),
            "tokens": len(orchestrator.inventory["tokens"]),
            "vulnerabilities": len(orchestrator.inventory["vulnerabilities"]),
        },
    }


@router.get("/inventory")
async def get_inventory():
    """Get full cookie/token inventory."""
    return orchestrator.inventory


@router.get("/report")
async def get_report():
    """Download attack report."""
    report = orchestrator.generate_attack_report()
    return {"report": report}


@router.get("/history")
async def get_history(limit: int = 10):
    """Get attack history."""
    return attack_history[-limit:]


@router.get("/dashboard", response_class=HTMLResponse)
async def get_dashboard():
    """Serve attack dashboard UI."""
    return generate_dashboard_html()
