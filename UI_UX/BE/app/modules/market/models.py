from __future__ import annotations

from datetime import date, datetime

from sqlalchemy import Date, Float, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base

# 1-minute bars from vnstock (VCI), prices in VND. 5m/15m are bucketed from these at read time.
# shortcut: only 1m is stored (180 days back); add a 5m table when a longer intraday history is needed.


class IntradayBar(Base):
    __tablename__ = "intraday_bars"
    __table_args__ = {"schema": "market"}

    symbol: Mapped[str] = mapped_column(String(10), primary_key=True)
    ts: Mapped[datetime] = mapped_column(primary_key=True)
    open: Mapped[float] = mapped_column(Float, nullable=False)
    high: Mapped[float] = mapped_column(Float, nullable=False)
    low: Mapped[float] = mapped_column(Float, nullable=False)
    close: Mapped[float] = mapped_column(Float, nullable=False)
    volume: Mapped[float] = mapped_column(Float, nullable=False)


class LastQuote(Base):
    """Today's running OHLC per symbol, rebuilt by the worker from the bars it just fetched."""

    __tablename__ = "last_quotes"
    __table_args__ = {"schema": "market"}

    symbol: Mapped[str] = mapped_column(String(10), primary_key=True)
    day: Mapped[date] = mapped_column(Date, nullable=False)
    open: Mapped[float] = mapped_column(Float, nullable=False)
    high: Mapped[float] = mapped_column(Float, nullable=False)
    low: Mapped[float] = mapped_column(Float, nullable=False)
    price: Mapped[float] = mapped_column(Float, nullable=False)
    volume: Mapped[float] = mapped_column(Float, nullable=False)
    ts: Mapped[datetime] = mapped_column(nullable=False)


class IntradaySyncState(Base):
    __tablename__ = "intraday_sync_state"
    __table_args__ = {"schema": "market"}

    symbol: Mapped[str] = mapped_column(String(10), primary_key=True)
    last_ok_at: Mapped[datetime | None] = mapped_column(nullable=True)
    last_bar_ts: Mapped[datetime | None] = mapped_column(nullable=True)
    last_error: Mapped[str | None] = mapped_column(Text, nullable=True)
    last_error_at: Mapped[datetime | None] = mapped_column(nullable=True)
