# app/routes/charts.py
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.db import get_db
from app.models import CarbonEntry
from datetime import datetime, timedelta

router = APIRouter(prefix="/api/charts", tags=["Charts"])


@router.get("/by-category")
def get_by_category(db: Session = Depends(get_db)):
    """Total CO2 per activity type — for Pie/Bar chart"""
    results = (
        db.query(
            CarbonEntry.activity_type,
            func.sum(CarbonEntry.co2_equivalent).label("total")
        )
        .group_by(CarbonEntry.activity_type)
        .all()
    )
    return [
        {"category": r.activity_type, "total": float(r.total or 0)}
        for r in results
    ]


@router.get("/over-time")
def get_over_time(days: int = 30, db: Session = Depends(get_db)):
    """Daily CO2 totals for last N days — for Line chart"""
    since = datetime.utcnow() - timedelta(days=days)
    results = (
        db.query(
            func.date(CarbonEntry.recorded_at).label("date"),
            func.sum(CarbonEntry.co2_equivalent).label("total")
        )
        .filter(CarbonEntry.recorded_at >= since)
        .group_by(func.date(CarbonEntry.recorded_at))
        .order_by(func.date(CarbonEntry.recorded_at))
        .all()
    )
    return [
        {"date": str(r.date), "total": float(r.total or 0)}
        for r in results
    ]


@router.get("/summary")
def get_summary(db: Session = Depends(get_db)):
    """Dashboard summary cards"""
    total = db.query(func.sum(CarbonEntry.co2_equivalent)).scalar() or 0
    count = db.query(func.count(CarbonEntry.id)).scalar() or 0
    avg   = db.query(func.avg(CarbonEntry.co2_equivalent)).scalar() or 0
    return {
        "total_co2_kg":       round(float(total), 2),
        "total_entries":      count,
        "average_per_entry":  round(float(avg), 2)
    }


@router.get("/recent")
def get_recent(limit: int = 5, db: Session = Depends(get_db)):
    """Last N entries — for a recent activity table"""
    results = (
        db.query(CarbonEntry)
        .order_by(CarbonEntry.recorded_at.desc())
        .limit(limit)
        .all()
    )
    return [
        {
            "activity": r.activity_type,
            "description": r.description,
            "co2_kg": float(r.co2_equivalent or 0),
            "unit": r.unit,
            "source": r.source,
            "date": str(r.recorded_at)
        }
        for r in results
    ]