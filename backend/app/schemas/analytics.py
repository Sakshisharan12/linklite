from typing import List
from pydantic import BaseModel


class AnalyticsBreakdownItem(BaseModel):
    name: str
    value: int


class ClickOverTimeItem(BaseModel):
    date: str
    clicks: int


class LinkAnalyticsResponse(BaseModel):
    total_clicks: int
    clicks_over_time: List[ClickOverTimeItem]
    browsers: List[AnalyticsBreakdownItem]
    os: List[AnalyticsBreakdownItem]
    devices: List[AnalyticsBreakdownItem]
    countries: List[AnalyticsBreakdownItem]
    referrers: List[AnalyticsBreakdownItem]
