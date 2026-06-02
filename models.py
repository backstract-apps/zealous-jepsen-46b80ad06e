from sqlalchemy.ext.declarative import as_declarative, declared_attr
from sqlalchemy.orm import class_mapper
import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import Column, Integer, String, Boolean, DateTime, Time, Float, Text, ForeignKey, JSON, Numeric, Date, \
    TIMESTAMP, UUID, LargeBinary, text as text_sql, Interval
from sqlalchemy.types import Enum
from sqlalchemy.ext.declarative import declarative_base


@as_declarative()
class Base:
    id: int
    __name__: str

    # Auto-generate table name if not provided
    @declared_attr
    def __tablename__(cls):
        return cls.__name__.lower()

    # Generic to_dict() method
    def to_dict(self):
        """
        Converts the SQLAlchemy model instance to a dictionary, ensuring UUID fields are converted to strings.
        """
        result = {}
        for column in class_mapper(self.__class__).columns:
            value = getattr(self, column.key)
                # Handle UUID fields
            if isinstance(value, uuid.UUID):
                value = str(value)
            # Handle datetime fields
            elif isinstance(value, datetime):
                value = value.isoformat()  # Convert to ISO 8601 string
            # Handle Decimal fields
            elif isinstance(value, Decimal):
                value = float(value)

            result[column.key] = value
        return result




class AuditProgressEvents(Base):
    __tablename__ = "audit_progress_events"

    id = Column(Integer, primary_key=True, autoincrement=True)
    audit_report_id = Column(Integer)
    module_type = Column(String)
    progress_pct = Column(Integer)
    event_status = Column(String)
    message = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class AuditReports(Base):
    __tablename__ = "audit_reports"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, nullable=True)
    target_url = Column(String)
    composite_score = Column(Float, nullable=True)
    status = Column(String)
    pdf_url = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class ModuleResults(Base):
    __tablename__ = "module_results"

    id = Column(Integer, primary_key=True, autoincrement=True)
    audit_report_id = Column(Integer)
    module_type = Column(String)
    score = Column(Float, nullable=True)
    issues_json = Column(String, nullable=True)
    recommendations_json = Column(String, nullable=True)
    raw_data_json = Column(String, nullable=True)
    completed_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class ReportComparisons(Base):
    __tablename__ = "report_comparisons"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    report_a_id = Column(Integer)
    report_b_id = Column(Integer)
    score_delta = Column(Float, nullable=True)
    diff_json = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class UrlSuggestions(Base):
    __tablename__ = "url_suggestions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    audit_report_id = Column(Integer)
    original_url = Column(String)
    suggested_url = Column(String)
    reason = Column(String, nullable=True)
    impact_level = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Users(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String)
    password = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


