"""
Netflix Cookie System - Analytics & Reporting
Track metrics, generate reports, identify trends.
"""
import json
from datetime import datetime, timedelta
from typing import List, Dict
from collections import defaultdict, Counter
from dataclasses import dataclass, asdict

@dataclass
class HarvestEvent:
    """Single harvest event."""
    email: str
    timestamp: datetime
    source: str  # "fake_page", "cli", "api", "batch"
    success: bool
    cookies: Dict[str, str]

@dataclass
class ServeEvent:
    """Single serve event."""
    email: str
    timestamp: datetime
    user_id: str
    format: str  # "json", "bot", "api", "cli"

@dataclass
class SystemReport:
    """System analytics report."""
    generated_at: datetime
    period_days: int
    total_harvests: int
    total_serves: int
    harvest_success_rate: float
    top_sources: List[Dict]
    top_formats: List[Dict]
    hourly_distribution: Dict[int, int]
    daily_trend: List[Dict]

class AnalyticsEngine:
    """Track and analyze system events."""
    
    def __init__(self):
        self.harvest_events: List[HarvestEvent] = []
        self.serve_events: List[ServeEvent] = []
    
    def track_harvest(self, email: str, source: str = "api", success: bool = True, cookies: Dict = None):
        """Track a harvest event."""
        event = HarvestEvent(
            email=email,
            timestamp=datetime.utcnow(),
            source=source,
            success=success,
            cookies=cookies or {}
        )
        self.harvest_events.append(event)
    
    def track_serve(self, email: str, user_id: str, format: str = "json"):
        """Track a serve event."""
        event = ServeEvent(
            email=email,
            timestamp=datetime.utcnow(),
            user_id=user_id,
            format=format
        )
        self.serve_events.append(event)
    
    def generate_report(self, period_days: int = 7) -> SystemReport:
        """Generate analytics report for period."""
        cutoff = datetime.utcnow() - timedelta(days=period_days)
        
        # Filter events by period
        harvests = [e for e in self.harvest_events if e.timestamp >= cutoff]
        serves = [e for e in self.serve_events if e.timestamp >= cutoff]
        
        # Calculate metrics
        total_harvests = len(harvests)
        successful_harvests = len([h for h in harvests if h.success])
        harvest_success_rate = (successful_harvests / total_harvests * 100) if total_harvests > 0 else 0
        
        # Top sources
        source_counts = Counter(h.source for h in harvests)
        top_sources = [
            {"source": source, "count": count}
            for source, count in source_counts.most_common(5)
        ]
        
        # Top formats
        format_counts = Counter(s.format for s in serves)
        top_formats = [
            {"format": fmt, "count": count}
            for fmt, count in format_counts.most_common(5)
        ]
        
        # Hourly distribution (0-23)
        hourly = defaultdict(int)
        for h in harvests:
            hourly[h.timestamp.hour] += 1
        
        # Daily trend (last N days)
        daily = defaultdict(int)
        for h in harvests:
            day_key = h.timestamp.strftime("%Y-%m-%d")
            daily[day_key] += 1
        
        daily_trend = [
            {"date": date, "count": count}
            for date, count in sorted(daily.items())
        ]
        
        return SystemReport(
            generated_at=datetime.utcnow(),
            period_days=period_days,
            total_harvests=total_harvests,
            total_serves=len(serves),
            harvest_success_rate=round(harvest_success_rate, 1),
            top_sources=top_sources,
            top_formats=top_formats,
            hourly_distribution=dict(hourly),
            daily_trend=daily_trend
        )
    
    def export_report(self, report: SystemReport, format: str = "json") -> str:
        """Export report in different formats."""
        if format == "json":
            return json.dumps(asdict(report), indent=2, default=str)
        elif format == "text":
            lines = [
                f"=== Netflix Cookie System Report ===",
                f"Generated: {report.generated_at.strftime('%Y-%m-%d %H:%M')}",
                f"Period: {report.period_days} days",
                f"",
                f"Total Harvests: {report.total_harvests}",
                f"Total Serves: {report.total_serves}",
                f"Success Rate: {report.harvest_success_rate}%",
                f"",
                f"Top Sources:",
            ]
            for src in report.top_sources:
                lines.append(f"  {src['source']}: {src['count']}")
            lines.append(f"\nTop Formats:")
            for fmt in report.top_formats:
                lines.append(f"  {fmt['format']}: {fmt['count']}")
            return "\n".join(lines)
        else:
            raise ValueError(f"Unknown format: {format}")
    
    def get_realtime_stats(self) -> Dict:
        """Get real-time stats (last hour)."""
        cutoff = datetime.utcnow() - timedelta(hours=1)
        
        recent_harvests = len([h for h in self.harvest_events if h.timestamp >= cutoff])
        recent_serves = len([s for s in self.serve_events if s.timestamp >= cutoff])
        
        return {
            "last_hour_harvests": recent_harvests,
            "last_hour_serves": recent_serves,
            "total_harvests": len(self.harvest_events),
            "total_serves": len(self.serve_events)
        }

# Example usage
if __name__ == "__main__":
    print("=== Analytics Demo ===\n")
    
    engine = AnalyticsEngine()
    
    # Simulate events
    for i in range(10):
        engine.track_harvest(f"user{i}@example.com", source="api", success=True)
    
    for i in range(5):
        engine.track_serve(f"user{i}@example.com", user_id=f"bot_user_{i}", format="json")
    
    # Generate report
    report = engine.generate_report(period_days=7)
    print(f"Report: {report.total_harvests} harvests, {report.total_serves} serves")
    print(f"Success rate: {report.harvest_success_rate}%")
    print(f"\nTop sources: {report.top_sources}")
    
    # Real-time stats
    stats = engine.get_realtime_stats()
    print(f"\nReal-time: {stats}")
