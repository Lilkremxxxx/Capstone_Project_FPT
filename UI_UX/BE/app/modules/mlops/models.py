from __future__ import annotations

from datetime import date, datetime
from uuid import UUID

from sqlalchemy import BigInteger, Date, Float, ForeignKey, Index, Integer, SmallInteger, String, Text, UniqueConstraint
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base, TimestampMixin, UUIDPrimaryKeyMixin


class ApiToken(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Bearer token for the GPU machines (`fst_` + 32 random bytes). Only the sha256 is stored."""

    __tablename__ = "api_tokens"

    name: Mapped[str] = mapped_column(String(80), nullable=False)
    prefix: Mapped[str] = mapped_column(String(12), nullable=False)
    token_hash: Mapped[str] = mapped_column(String(64), nullable=False, unique=True)
    created_by: Mapped[UUID] = mapped_column(ForeignKey("app.users.id", ondelete="CASCADE"), nullable=False)
    last_used_at: Mapped[datetime | None] = mapped_column(nullable=True)
    revoked_at: Mapped[datetime | None] = mapped_column(nullable=True)


class Machine(Base):
    __tablename__ = "machines"
    __table_args__ = {"schema": "mlops"}

    name: Mapped[str] = mapped_column(String(60), primary_key=True)
    gpu: Mapped[str | None] = mapped_column(String(120), nullable=True)
    vram_gb: Mapped[float | None] = mapped_column(Float, nullable=True)
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="idle")
    info: Mapped[dict[str, object]] = mapped_column(JSONB, nullable=False, default=dict)
    last_heartbeat: Mapped[datetime | None] = mapped_column(nullable=True)


class Experiment(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "experiments"
    __table_args__ = {"schema": "mlops"}

    name: Mapped[str] = mapped_column(String(120), nullable=False, unique=True)
    direction: Mapped[str | None] = mapped_column(String(20), nullable=True)  # T0 / T1+ / T3a / T3b / T4
    encoder: Mapped[str | None] = mapped_column(String(120), nullable=True)
    note: Mapped[str] = mapped_column(Text, nullable=False, default="")


class Run(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "runs"
    __table_args__ = {"schema": "mlops"}

    experiment_id: Mapped[UUID] = mapped_column(ForeignKey("mlops.experiments.id", ondelete="CASCADE"), nullable=False)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    machine: Mapped[str | None] = mapped_column(String(60), nullable=True)
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="running")  # queued/running/done/failed
    params_count: Mapped[int | None] = mapped_column(BigInteger, nullable=True)
    vram_gb: Mapped[float | None] = mapped_column(Float, nullable=True)
    train_seconds: Mapped[float | None] = mapped_column(Float, nullable=True)
    config: Mapped[dict[str, object]] = mapped_column(JSONB, nullable=False, default=dict)
    started_at: Mapped[datetime | None] = mapped_column(nullable=True)
    finished_at: Mapped[datetime | None] = mapped_column(nullable=True)


class RunEvent(Base):
    __tablename__ = "run_events"
    __table_args__ = (Index("ix_run_events_run", "run_id", "id"), {"schema": "mlops"})

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    run_id: Mapped[UUID] = mapped_column(ForeignKey("mlops.runs.id", ondelete="CASCADE"), nullable=False)
    ts: Mapped[datetime] = mapped_column(nullable=False)
    epoch: Mapped[int | None] = mapped_column(Integer, nullable=True)
    step: Mapped[int | None] = mapped_column(Integer, nullable=True)
    metrics: Mapped[dict[str, object]] = mapped_column(JSONB, nullable=False, default=dict)
    message: Mapped[str | None] = mapped_column(Text, nullable=True)


class RunArtifact(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "run_artifacts"
    __table_args__ = {"schema": "mlops"}

    run_id: Mapped[UUID] = mapped_column(ForeignKey("mlops.runs.id", ondelete="CASCADE"), nullable=False)
    kind: Mapped[str] = mapped_column(String(20), nullable=False)  # preds / log / other
    filename: Mapped[str] = mapped_column(String(200), nullable=False)
    path: Mapped[str] = mapped_column(Text, nullable=False)
    sha256: Mapped[str] = mapped_column(String(64), nullable=False)
    size: Mapped[int] = mapped_column(BigInteger, nullable=False)
    rows: Mapped[int | None] = mapped_column(BigInteger, nullable=True)
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="queued")  # queued/processing/done/failed
    error: Mapped[str | None] = mapped_column(Text, nullable=True)


class RunMetric(UUIDPrimaryKeyMixin, Base):
    __tablename__ = "run_metrics"
    __table_args__ = (UniqueConstraint("run_id", "split", name="uq_run_metrics_run_split"), {"schema": "mlops"})

    run_id: Mapped[UUID] = mapped_column(ForeignKey("mlops.runs.id", ondelete="CASCADE"), nullable=False)
    artifact_id: Mapped[UUID | None] = mapped_column(
        ForeignKey("mlops.run_artifacts.id", ondelete="SET NULL"), nullable=True
    )
    split: Mapped[str] = mapped_column(String(20), nullable=False)
    n: Mapped[int] = mapped_column(Integer, nullable=False)
    mcc: Mapped[float | None] = mapped_column(Float, nullable=True)
    macro_f1: Mapped[float | None] = mapped_column(Float, nullable=True)
    ic: Mapped[float | None] = mapped_column(Float, nullable=True)
    ci: Mapped[dict[str, object]] = mapped_column(
        JSONB, nullable=False, default=dict
    )  # {mcc:[lo,hi], macro_f1:[..], ic:[..]}
    confusion: Mapped[dict[str, object]] = mapped_column(JSONB, nullable=False, default=dict)
    computed_at: Mapped[datetime] = mapped_column(nullable=False)


class Prediction(Base):
    __tablename__ = "predictions"
    __table_args__ = (Index("ix_predictions_run_ticker_date", "run_id", "ticker", "date"), {"schema": "mlops"})

    run_id: Mapped[UUID] = mapped_column(ForeignKey("mlops.runs.id", ondelete="CASCADE"), primary_key=True)
    sample_id: Mapped[str] = mapped_column(String(80), primary_key=True)
    ticker: Mapped[str] = mapped_column(String(10), nullable=False)
    date: Mapped[date] = mapped_column(Date, nullable=False)
    split: Mapped[str] = mapped_column(String(20), nullable=False)
    label_direction: Mapped[int | None] = mapped_column(SmallInteger, nullable=True)
    excess_return_5d: Mapped[float | None] = mapped_column(Float, nullable=True)
    p_flat: Mapped[float] = mapped_column(Float, nullable=False)
    p_down: Mapped[float] = mapped_column(Float, nullable=False)
    p_up: Mapped[float] = mapped_column(Float, nullable=False)
    pred_excess: Mapped[float | None] = mapped_column(Float, nullable=True)
    pred_label: Mapped[int] = mapped_column(SmallInteger, nullable=False)  # -1 FLAT / 0 DOWN / 1 UP (argmax)
    explanation: Mapped[str | None] = mapped_column(Text, nullable=True)
