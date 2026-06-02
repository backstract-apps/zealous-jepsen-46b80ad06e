from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class AuditProgressEvents(BaseModel):
    audit_report_id: int
    module_type: str
    progress_pct: int
    event_status: str
    message: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadAuditProgressEvents(BaseModel):
    audit_report_id: int
    module_type: str
    progress_pct: int
    event_status: str
    message: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class AuditReports(BaseModel):
    user_id: Optional[Union[int, float]]=None
    target_url: str
    composite_score: Optional[float]=None
    status: str
    pdf_url: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadAuditReports(BaseModel):
    user_id: Optional[Union[int, float]]=None
    target_url: str
    composite_score: Optional[float]=None
    status: str
    pdf_url: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class ModuleResults(BaseModel):
    audit_report_id: int
    module_type: str
    score: Optional[float]=None
    issues_json: Optional[str]=None
    recommendations_json: Optional[str]=None
    raw_data_json: Optional[str]=None
    completed_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None


class ReadModuleResults(BaseModel):
    audit_report_id: int
    module_type: str
    score: Optional[float]=None
    issues_json: Optional[str]=None
    recommendations_json: Optional[str]=None
    raw_data_json: Optional[str]=None
    completed_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class ReportComparisons(BaseModel):
    user_id: int
    report_a_id: int
    report_b_id: int
    score_delta: Optional[float]=None
    diff_json: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadReportComparisons(BaseModel):
    user_id: int
    report_a_id: int
    report_b_id: int
    score_delta: Optional[float]=None
    diff_json: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class UrlSuggestions(BaseModel):
    audit_report_id: int
    original_url: str
    suggested_url: str
    reason: Optional[str]=None
    impact_level: str
    created_at_dt: Optional[Any]=None


class ReadUrlSuggestions(BaseModel):
    audit_report_id: int
    original_url: str
    suggested_url: str
    reason: Optional[str]=None
    impact_level: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Users(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None


class ReadUsers(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostAuditReports(BaseModel):
    user_id: Optional[Union[int, float]]=None
    target_url: str = Field(..., max_length=100)
    composite_score: Optional[Any]=None
    status: str = Field(..., max_length=20)
    pdf_url: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutAuditReportsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Optional[Union[int, float]]=None
    target_url: str = Field(..., max_length=100)
    composite_score: Optional[Any]=None
    status: str = Field(..., max_length=20)
    pdf_url: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostModuleResults(BaseModel):
    audit_report_id: Union[int, float] = Field(...)
    module_type: str = Field(..., max_length=50)
    score: Optional[Any]=None
    issues_json: Optional[str]=None
    recommendations_json: Optional[str]=None
    raw_data_json: Optional[str]=None
    completed_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutModuleResultsId(BaseModel):
    id: str = Field(..., max_length=100)
    audit_report_id: Union[int, float] = Field(...)
    module_type: str = Field(..., max_length=50)
    score: Optional[Any]=None
    issues_json: Optional[str]=None
    recommendations_json: Optional[str]=None
    raw_data_json: Optional[str]=None
    completed_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostReportComparisons(BaseModel):
    user_id: Union[int, float] = Field(...)
    report_a_id: Union[int, float] = Field(...)
    report_b_id: Union[int, float] = Field(...)
    score_delta: Optional[Any]=None
    diff_json: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutReportComparisonsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    report_a_id: Union[int, float] = Field(...)
    report_b_id: Union[int, float] = Field(...)
    score_delta: Optional[Any]=None
    diff_json: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostAuditProgressEvents(BaseModel):
    audit_report_id: Union[int, float] = Field(...)
    module_type: str = Field(..., max_length=50)
    progress_pct: Union[int, float] = Field(...)
    event_status: str = Field(..., max_length=20)
    message: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutAuditProgressEventsId(BaseModel):
    id: str = Field(..., max_length=100)
    audit_report_id: Union[int, float] = Field(...)
    module_type: str = Field(..., max_length=50)
    progress_pct: Union[int, float] = Field(...)
    event_status: str = Field(..., max_length=20)
    message: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUrlSuggestions(BaseModel):
    audit_report_id: Union[int, float] = Field(...)
    original_url: str = Field(..., max_length=100)
    suggested_url: str = Field(..., max_length=100)
    reason: Optional[str]=None
    impact_level: str = Field(..., max_length=20)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUrlSuggestionsId(BaseModel):
    id: str = Field(..., max_length=100)
    audit_report_id: Union[int, float] = Field(...)
    original_url: str = Field(..., max_length=100)
    suggested_url: str = Field(..., max_length=100)
    reason: Optional[str]=None
    impact_level: str = Field(..., max_length=20)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetModuleResultsIdQueryParams(BaseModel):
    """Query parameter validation for get_module_results_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetAuditReportsIdQueryParams(BaseModel):
    """Query parameter validation for get_audit_reports_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteAuditReportsIdQueryParams(BaseModel):
    """Query parameter validation for delete_audit_reports_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteModuleResultsIdQueryParams(BaseModel):
    """Query parameter validation for delete_module_results_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetReportComparisonsIdQueryParams(BaseModel):
    """Query parameter validation for get_report_comparisons_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteReportComparisonsIdQueryParams(BaseModel):
    """Query parameter validation for delete_report_comparisons_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetAuditProgressEventsIdQueryParams(BaseModel):
    """Query parameter validation for get_audit_progress_events_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteAuditProgressEventsIdQueryParams(BaseModel):
    """Query parameter validation for delete_audit_progress_events_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUrlSuggestionsIdQueryParams(BaseModel):
    """Query parameter validation for get_url_suggestions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUrlSuggestionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_url_suggestions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
