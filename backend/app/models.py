from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import CheckConstraint, DateTime, Numeric, String, Text, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column

from .database import Base


class Patient(Base):
    __tablename__ = 'patients'
    __table_args__ = (
        UniqueConstraint('identity_name', 'date_of_birth', name='uq_patient_identity'),
        CheckConstraint('glucose > 0 AND haemoglobin > 0 AND cholesterol > 0', name='ck_positive_labs'),
    )
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    full_name: Mapped[str] = mapped_column(String(120))
    identity_name: Mapped[str] = mapped_column(String(120, collation='utf8mb4_bin'))
    date_of_birth: Mapped[date]
    email: Mapped[str] = mapped_column(String(254))
    glucose: Mapped[Decimal] = mapped_column(Numeric(14, 6))
    haemoglobin: Mapped[Decimal] = mapped_column(Numeric(14, 6))
    cholesterol: Mapped[Decimal] = mapped_column(Numeric(14, 6))
    remarks: Mapped[str] = mapped_column(Text)
    review_priority: Mapped[str] = mapped_column(String(16))
    ai_status: Mapped[str] = mapped_column(String(16))
    ai_provider: Mapped[str] = mapped_column(String(32))
    ai_model: Mapped[str] = mapped_column(String(100))
    ai_generated_at: Mapped[datetime] = mapped_column(DateTime)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), onupdate=func.now())
