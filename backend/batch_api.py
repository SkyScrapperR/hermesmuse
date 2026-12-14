"""
Netflix Cookie System - Batch API Endpoints
Add batch operations to main API.
"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Optional
import sys
import os

sys.path.insert(0, os.path.dirname(__file__))
from advanced_features import BatchProcessor
from email_cleaner import EmailCleaner
from analytics import AnalyticsEngine

router = APIRouter(prefix="/api/batch", tags=["batch"])

# Global analytics engine
analytics = AnalyticsEngine()

class BulkHarvestRequest(BaseModel):
    emails: List[str]
    password_pattern: str = "***"

class BulkHarvestResponse(BaseModel):
    success: List[dict]
    failed: List[str]
    duplicate: List[str]

class EmailValidateRequest(BaseModel):
    emails: List[str]

class EmailValidateResponse(BaseModel):
    valid: List[str]
    invalid: List[str]
    results: List[dict]

@router.post("/harvest", response_model=BulkHarvestResponse)
async def bulk_harvest(request: BulkHarvestRequest):
    """Harvest multiple accounts at once."""
    results = BatchProcessor.bulk_harvest(request.emails, request.password_pattern)
    
    # Track analytics
    for acc in results["success"]:
        analytics.track_harvest(acc["email"], source="batch", success=True)
    
    return BulkHarvestResponse(**results)

@router.post("/validate-emails", response_model=EmailValidateResponse)
async def validate_emails(request: EmailValidateRequest):
    """Validate list of email addresses."""
    results = EmailCleaner.bulk_validate(request.emails)
    return EmailValidateResponse(**results)

@router.get("/analytics")
async def get_analytics(period_days: int = 7):
    """Get analytics report."""
    report = analytics.generate_report(period_days)
    return {
        "generated_at": report.generated_at.isoformat(),
        "period_days": report.period_days,
        "total_harvests": report.total_harvests,
        "total_serves": report.total_serves,
        "harvest_success_rate": report.harvest_success_rate,
        "top_sources": report.top_sources,
        "top_formats": report.top_formats,
        "daily_trend": report.daily_trend
    }

@router.get("/realtime")
async def realtime_stats():
    """Get real-time stats (last hour)."""
    return analytics.get_realtime_stats()

@router.post("/track-serve")
async def track_serve(email: str, user_id: str, format: str = "json"):
    """Track a serve event for analytics."""
    analytics.track_serve(email, user_id, format)
    return {"tracked": True}
