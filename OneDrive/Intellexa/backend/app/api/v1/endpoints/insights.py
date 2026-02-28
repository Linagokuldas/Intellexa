from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional

from app.core.database import get_postgres_session
from app.models.user import User
from app.schemas.insights import Insight, DashboardMetrics, ActivityItem
from app.services.insights import InsightsService

router = APIRouter()


async def get_current_user(
    db: AsyncSession = Depends(get_postgres_session)
) -> User:
    # TODO: Implement JWT token verification
    # For now, return a dummy user
    return User(
        id="dummy-id",
        email="user@example.com",
        name="Test User",
        organization_id="dummy-org-id"
    )


@router.get("/dashboard", response_model=DashboardMetrics)
async def get_dashboard_metrics(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_postgres_session)
):
    """Get dashboard metrics"""
    insights_service = InsightsService(db)
    metrics = await insights_service.get_dashboard_metrics(current_user.organization_id)
    return metrics


@router.get("/activity", response_model=List[ActivityItem])
async def get_activity_feed(
    limit: int = 50,
    offset: int = 0,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_postgres_session)
):
    """Get activity feed"""
    insights_service = InsightsService(db)
    activities = await insights_service.get_activity_feed(
        organization_id=current_user.organization_id,
        limit=limit,
        offset=offset
    )
    return activities


@router.get("/insights", response_model=List[Insight])
async def get_insights(
    insight_type: Optional[str] = None,
    severity: Optional[str] = None,
    limit: int = 20,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_postgres_session)
):
    """Get AI-generated insights"""
    insights_service = InsightsService(db)
    insights = await insights_service.get_insights(
        organization_id=current_user.organization_id,
        insight_type=insight_type,
        severity=severity,
        limit=limit
    )
    return insights


@router.get("/risks")
async def get_risk_signals(
    limit: int = 10,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_postgres_session)
):
    """Get risk signals and alerts"""
    insights_service = InsightsService(db)
    risks = await insights_service.get_risk_signals(
        organization_id=current_user.organization_id,
        limit=limit
    )
    return risks


@router.get("/summary")
async def get_weekly_summary(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_postgres_session)
):
    """Get weekly summary report"""
    insights_service = InsightsService(db)
    summary = await insights_service.get_weekly_summary(current_user.organization_id)
    return summary


@router.get("/bottlenecks")
async def get_bottlenecks(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_postgres_session)
):
    """Get identified bottlenecks"""
    insights_service = InsightsService(db)
    bottlenecks = await insights_service.get_bottlenecks(current_user.organization_id)
    return bottlenecks
