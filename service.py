from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from loguru import logger
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse, StreamingResponse
import models, schemas
import boto3
import jwt
from datetime import datetime, timezone, date, time
import requests
import math
import os
import json
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from agents import (
    Agent,
    Runner,
    RunConfig,
    ModelSettings,
    InputGuardrail,
    OutputGuardrail,
)
import agent_session_store as store


load_dotenv()


def convert_to_datetime(date_string):
    if date_string is None:
        return datetime.now()
    if not date_string.strip():
        return datetime.now()
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                return datetime.now()
    else:
        # Try to determine format based on first segment
        parts = date_string.split("-")
        if len(parts[0]) == 4:
            # Likely YYYY-MM-DD format
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        # Try DD-MM-YYYY format
        try:
            return datetime.strptime(date_string, "%d-%m-%Y")
        except ValueError:
            return datetime.now()

        # Fallback: try YYYY-MM-DD if not already tried
        if len(parts[0]) != 4:
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        return datetime.now()


class SessionStoreAdapter:

    def load_session(self, session_id: str) -> dict:
        return store.load_session_memory(session_id)

    def save_session(self, session_id: str, data: dict) -> None:
        store.save_session_memory(session_id, data)


_memory_adapter = SessionStoreAdapter()


async def agent_create_session(body: str):
    """Start a new chat session."""
    meta = store.create_session(title=body, session_id=body)
    return meta


async def agent_get_history(session_id: str):
    """Return the human-readable message history for a session."""
    if not store.get_session(session_id):
        raise HTTPException(404, "Session not found")
    messages = store.get_chat_history(session_id)
    return {"session_id": session_id, "messages": messages}


async def _agent_generate_title(
    first_message: str, run_config: RunConfig, agent: Agent
) -> str:
    """Ask the LLM for a short 4-word session title from the first user message."""
    try:
        result = await asyncio.wait_for(
            Runner.run(
                agent,
                f"Give a 4-word title (no quotes, no punctuation) that summarises this message: {first_message[:300]}",
                run_config=run_config,
            ),
            timeout=15,
        )
        title = str(result.final_output).strip()[:60]
        return title if title else first_message[:40]
    except Exception:
        return first_message[:40]


async def get_platform_auth_package_mayson_sso_auth_login_google(
    request: Request,
    db: Session,
):

    # define client

    try:
        import httpx

        async def google_login():
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJqYWluYWFyb2hpMjY3QGdtYWlsLmNvbSIsICJ1c2VyX2lkIjogIjM4NTU2OGZmM2Y5ZTQ3NDk4NGYzYjUyODUwMGY1YWVmIiwgIm9yZ19pZCI6ICJOQSIsICJzdGF0ZSI6ICJzaWdudXAiLCAicm9sZV9uYW1lIjogIk5BIiwgInJvbGVfaWQiOiAiTkEiLCAicGxhbl9pZCI6ICIxMDEiLCAiYWNjb3VudF92ZXJpZmllZCI6ICIxIiwgImFjY291bnRfc3RhdHVzIjogIjAiLCAidXNlcl9uYW1lIjogIkFhcm9oaSIsICJzaWdudXBfcXVlc3Rpb24iOiAwLCAidG9rZW5fbGltaXQiOiBudWxsLCAidG9rZW5fdHlwZSI6ICJhY2Nlc3MiLCAiZXhwIjogMTc4MDk4MDIxOSwgImV4cGlyeV90aW1lIjogMTc4MDk4MDIxOX2OmwG8kGtpq9Ih_pe3idLEWDDp0BBRkUUyFdN9-d8-KX7RImmGkdVQAw-QtRLr6tttKkumJ9ctAkH7f4ZKdBkC",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://cc1fbde45ead-in-south-01.mayson.dev/sigma/api/v1/sso/auth/google/login?collection_id=coll_a5bd05cb863145e1a1920cfdc8e099e5",
                    headers=headers,
                )

            res.raise_for_status()

            try:
                response_obj = dict(res.json())
                final_url = response_obj.get("value")
                return final_url
            except Exception as e:
                return f"https://mayson.dev/not-found?reason={str(e)}"

        return RedirectResponse(url=await google_login())
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def get_module_results(
    request: Request,
    db: Session,
):

    query = db.query(models.ModuleResults)

    module_results_all = query.all()
    module_results_all = (
        [new_data.to_dict() for new_data in module_results_all]
        if module_results_all
        else module_results_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"module_results_all": module_results_all},
    }
    return res


async def get_module_results_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ModuleResults)
    query = query.filter(and_(models.ModuleResults.id == id))

    module_results_one = query.first()

    module_results_one = (
        (
            module_results_one.to_dict()
            if hasattr(module_results_one, "to_dict")
            else vars(module_results_one)
        )
        if module_results_one
        else module_results_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"module_results_one": module_results_one},
    }
    return res


async def get_users(
    request: Request,
    db: Session,
):

    query = db.query(models.Users)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_all": users_all},
    }
    return res


async def get_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    users_one = query.first()

    users_one = (
        (users_one.to_dict() if hasattr(users_one, "to_dict") else vars(users_one))
        if users_one
        else users_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_one": users_one},
    }
    return res


async def post_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsers,
):
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "email": email,
        "password": password,
        "created_at_dt": created_at_dt,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    users_inserted_record = new_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_inserted_record": users_inserted_record},
    }
    return res


async def put_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersId,
):
    id: str = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        db.refresh(users_edited_record)

        users_edited_record = (
            users_edited_record.to_dict()
            if hasattr(users_edited_record, "to_dict")
            else vars(users_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_edited_record": users_edited_record},
    }
    return res


async def get_audit_reports(
    request: Request,
    db: Session,
):

    query = db.query(models.AuditReports)

    audit_reports_all = query.all()
    audit_reports_all = (
        [new_data.to_dict() for new_data in audit_reports_all]
        if audit_reports_all
        else audit_reports_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"audit_reports_all": audit_reports_all},
    }
    return res


async def get_audit_reports_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.AuditReports)
    query = query.filter(and_(models.AuditReports.id == id))

    audit_reports_one = query.first()

    audit_reports_one = (
        (
            audit_reports_one.to_dict()
            if hasattr(audit_reports_one, "to_dict")
            else vars(audit_reports_one)
        )
        if audit_reports_one
        else audit_reports_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"audit_reports_one": audit_reports_one},
    }
    return res


async def post_audit_reports(
    request: Request,
    db: Session,
    raw_data: schemas.PostAuditReports,
):
    user_id: Union[int, float] = raw_data.user_id
    target_url: str = raw_data.target_url
    composite_score: float = raw_data.composite_score
    status: str = raw_data.status
    pdf_url: str = raw_data.pdf_url
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "status": status,
        "pdf_url": pdf_url,
        "user_id": user_id,
        "target_url": target_url,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "composite_score": composite_score,
    }
    new_audit_reports = models.AuditReports(**record_to_be_added)
    db.add(new_audit_reports)
    db.commit()
    db.refresh(new_audit_reports)
    audit_reports_inserted_record = new_audit_reports.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"audit_reports_inserted_record": audit_reports_inserted_record},
    }
    return res


async def put_audit_reports_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutAuditReportsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    target_url: str = raw_data.target_url
    composite_score: float = raw_data.composite_score
    status: str = raw_data.status
    pdf_url: str = raw_data.pdf_url
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.AuditReports)
    query = query.filter(and_(models.AuditReports.id == id))
    audit_reports_edited_record = query.first()

    if audit_reports_edited_record:
        for key, value in {
            "id": id,
            "status": status,
            "pdf_url": pdf_url,
            "user_id": user_id,
            "target_url": target_url,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "composite_score": composite_score,
        }.items():
            setattr(audit_reports_edited_record, key, value)

        db.commit()

        db.refresh(audit_reports_edited_record)

        audit_reports_edited_record = (
            audit_reports_edited_record.to_dict()
            if hasattr(audit_reports_edited_record, "to_dict")
            else vars(audit_reports_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"audit_reports_edited_record": audit_reports_edited_record},
    }
    return res


async def delete_audit_reports_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.AuditReports)
    query = query.filter(and_(models.AuditReports.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        audit_reports_deleted = record_to_delete.to_dict()
    else:
        audit_reports_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"audit_reports_deleted": audit_reports_deleted},
    }
    return res


async def post_module_results(
    request: Request,
    db: Session,
    raw_data: schemas.PostModuleResults,
):
    audit_report_id: Union[int, float] = raw_data.audit_report_id
    module_type: str = raw_data.module_type
    score: float = raw_data.score
    issues_json: str = raw_data.issues_json
    recommendations_json: str = raw_data.recommendations_json
    raw_data_json: str = raw_data.raw_data_json
    completed_at_dt: str = convert_to_datetime(raw_data.completed_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "score": score,
        "issues_json": issues_json,
        "module_type": module_type,
        "created_at_dt": created_at_dt,
        "raw_data_json": raw_data_json,
        "audit_report_id": audit_report_id,
        "completed_at_dt": completed_at_dt,
        "recommendations_json": recommendations_json,
    }
    new_module_results = models.ModuleResults(**record_to_be_added)
    db.add(new_module_results)
    db.commit()
    db.refresh(new_module_results)
    module_results_inserted_record = new_module_results.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"module_results_inserted_record": module_results_inserted_record},
    }
    return res


async def put_module_results_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutModuleResultsId,
):
    id: str = raw_data.id
    audit_report_id: Union[int, float] = raw_data.audit_report_id
    module_type: str = raw_data.module_type
    score: float = raw_data.score
    issues_json: str = raw_data.issues_json
    recommendations_json: str = raw_data.recommendations_json
    raw_data_json: str = raw_data.raw_data_json
    completed_at_dt: str = convert_to_datetime(raw_data.completed_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.ModuleResults)
    query = query.filter(and_(models.ModuleResults.id == id))
    module_results_edited_record = query.first()

    if module_results_edited_record:
        for key, value in {
            "id": id,
            "score": score,
            "issues_json": issues_json,
            "module_type": module_type,
            "created_at_dt": created_at_dt,
            "raw_data_json": raw_data_json,
            "audit_report_id": audit_report_id,
            "completed_at_dt": completed_at_dt,
            "recommendations_json": recommendations_json,
        }.items():
            setattr(module_results_edited_record, key, value)

        db.commit()

        db.refresh(module_results_edited_record)

        module_results_edited_record = (
            module_results_edited_record.to_dict()
            if hasattr(module_results_edited_record, "to_dict")
            else vars(module_results_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"module_results_edited_record": module_results_edited_record},
    }
    return res


async def delete_module_results_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ModuleResults)
    query = query.filter(and_(models.ModuleResults.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        module_results_deleted = record_to_delete.to_dict()
    else:
        module_results_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"module_results_deleted": module_results_deleted},
    }
    return res


async def get_report_comparisons(
    request: Request,
    db: Session,
):

    query = db.query(models.ReportComparisons)

    report_comparisons_all = query.all()
    report_comparisons_all = (
        [new_data.to_dict() for new_data in report_comparisons_all]
        if report_comparisons_all
        else report_comparisons_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"report_comparisons_all": report_comparisons_all},
    }
    return res


async def get_audit_progress_events(
    request: Request,
    db: Session,
):

    query = db.query(models.AuditProgressEvents)

    audit_progress_events_all = query.all()
    audit_progress_events_all = (
        [new_data.to_dict() for new_data in audit_progress_events_all]
        if audit_progress_events_all
        else audit_progress_events_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"audit_progress_events_all": audit_progress_events_all},
    }
    return res


async def get_report_comparisons_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ReportComparisons)
    query = query.filter(and_(models.ReportComparisons.id == id))

    report_comparisons_one = query.first()

    report_comparisons_one = (
        (
            report_comparisons_one.to_dict()
            if hasattr(report_comparisons_one, "to_dict")
            else vars(report_comparisons_one)
        )
        if report_comparisons_one
        else report_comparisons_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"report_comparisons_one": report_comparisons_one},
    }
    return res


async def post_report_comparisons(
    request: Request,
    db: Session,
    raw_data: schemas.PostReportComparisons,
):
    user_id: Union[int, float] = raw_data.user_id
    report_a_id: Union[int, float] = raw_data.report_a_id
    report_b_id: Union[int, float] = raw_data.report_b_id
    score_delta: float = raw_data.score_delta
    diff_json: str = raw_data.diff_json
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "diff_json": diff_json,
        "report_a_id": report_a_id,
        "report_b_id": report_b_id,
        "score_delta": score_delta,
        "created_at_dt": created_at_dt,
    }
    new_report_comparisons = models.ReportComparisons(**record_to_be_added)
    db.add(new_report_comparisons)
    db.commit()
    db.refresh(new_report_comparisons)
    report_comparisons_inserted_record = new_report_comparisons.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "report_comparisons_inserted_record": report_comparisons_inserted_record
        },
    }
    return res


async def put_report_comparisons_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutReportComparisonsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    report_a_id: Union[int, float] = raw_data.report_a_id
    report_b_id: Union[int, float] = raw_data.report_b_id
    score_delta: float = raw_data.score_delta
    diff_json: str = raw_data.diff_json
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.ReportComparisons)
    query = query.filter(and_(models.ReportComparisons.id == id))
    report_comparisons_edited_record = query.first()

    if report_comparisons_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "diff_json": diff_json,
            "report_a_id": report_a_id,
            "report_b_id": report_b_id,
            "score_delta": score_delta,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(report_comparisons_edited_record, key, value)

        db.commit()

        db.refresh(report_comparisons_edited_record)

        report_comparisons_edited_record = (
            report_comparisons_edited_record.to_dict()
            if hasattr(report_comparisons_edited_record, "to_dict")
            else vars(report_comparisons_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"report_comparisons_edited_record": report_comparisons_edited_record},
    }
    return res


async def get_url_suggestions(
    request: Request,
    db: Session,
):

    query = db.query(models.UrlSuggestions)

    url_suggestions_all = query.all()
    url_suggestions_all = (
        [new_data.to_dict() for new_data in url_suggestions_all]
        if url_suggestions_all
        else url_suggestions_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"url_suggestions_all": url_suggestions_all},
    }
    return res


async def delete_report_comparisons_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ReportComparisons)
    query = query.filter(and_(models.ReportComparisons.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        report_comparisons_deleted = record_to_delete.to_dict()
    else:
        report_comparisons_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"report_comparisons_deleted": report_comparisons_deleted},
    }
    return res


async def get_audit_progress_events_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.AuditProgressEvents)
    query = query.filter(and_(models.AuditProgressEvents.id == id))

    audit_progress_events_one = query.first()

    audit_progress_events_one = (
        (
            audit_progress_events_one.to_dict()
            if hasattr(audit_progress_events_one, "to_dict")
            else vars(audit_progress_events_one)
        )
        if audit_progress_events_one
        else audit_progress_events_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"audit_progress_events_one": audit_progress_events_one},
    }
    return res


async def post_audit_progress_events(
    request: Request,
    db: Session,
    raw_data: schemas.PostAuditProgressEvents,
):
    audit_report_id: Union[int, float] = raw_data.audit_report_id
    module_type: str = raw_data.module_type
    progress_pct: Union[int, float] = raw_data.progress_pct
    event_status: str = raw_data.event_status
    message: str = raw_data.message
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "message": message,
        "module_type": module_type,
        "event_status": event_status,
        "progress_pct": progress_pct,
        "created_at_dt": created_at_dt,
        "audit_report_id": audit_report_id,
    }
    new_audit_progress_events = models.AuditProgressEvents(**record_to_be_added)
    db.add(new_audit_progress_events)
    db.commit()
    db.refresh(new_audit_progress_events)
    audit_progress_events_inserted_record = new_audit_progress_events.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "audit_progress_events_inserted_record": audit_progress_events_inserted_record
        },
    }
    return res


async def put_audit_progress_events_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutAuditProgressEventsId,
):
    id: str = raw_data.id
    audit_report_id: Union[int, float] = raw_data.audit_report_id
    module_type: str = raw_data.module_type
    progress_pct: Union[int, float] = raw_data.progress_pct
    event_status: str = raw_data.event_status
    message: str = raw_data.message
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.AuditProgressEvents)
    query = query.filter(and_(models.AuditProgressEvents.id == id))
    audit_progress_events_edited_record = query.first()

    if audit_progress_events_edited_record:
        for key, value in {
            "id": id,
            "message": message,
            "module_type": module_type,
            "event_status": event_status,
            "progress_pct": progress_pct,
            "created_at_dt": created_at_dt,
            "audit_report_id": audit_report_id,
        }.items():
            setattr(audit_progress_events_edited_record, key, value)

        db.commit()

        db.refresh(audit_progress_events_edited_record)

        audit_progress_events_edited_record = (
            audit_progress_events_edited_record.to_dict()
            if hasattr(audit_progress_events_edited_record, "to_dict")
            else vars(audit_progress_events_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "audit_progress_events_edited_record": audit_progress_events_edited_record
        },
    }
    return res


async def delete_audit_progress_events_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.AuditProgressEvents)
    query = query.filter(and_(models.AuditProgressEvents.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        audit_progress_events_deleted = record_to_delete.to_dict()
    else:
        audit_progress_events_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"audit_progress_events_deleted": audit_progress_events_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_callback(
    request: Request,
    db: Session,
):

    user_identity: str = "i"

    user_password: str = "top_secret_area_51"

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(user_password)

    # get user email from request

    try:
        param_obj = dict(request.query_params)

        not_found_page = "https://mayson.dev/not-found"
        user_identity = param_obj.get(
            "user_email", "no-user-identity-received-from-backend"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))
    has_a_record = query.count() > 0

    if has_a_record:
        pass

    else:

        record_to_be_added = {"email": user_identity, "password": encrypt_pass}
        new_users = models.Users(**record_to_be_added)
        db.add(new_users)
        db.commit()
        db.refresh(new_users)
        post_user_record = new_users.to_dict()

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """5KTp6MqjVAQBFWVOKoPnAUBhOxkF83EqBwbBbgP70bw="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    # define client

    try:
        request_token = generated_jwt or "no-generated-jwt"
        request_provider = param_obj.get("provider", "no-provider-from-backend")
        final_url = f'{param_obj.get("frontend-redirect", not_found_page)}?token={request_token}&provider={request_provider}'

        return RedirectResponse(url=final_url)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def get_url_suggestions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UrlSuggestions)
    query = query.filter(and_(models.UrlSuggestions.id == id))

    url_suggestions_one = query.first()

    url_suggestions_one = (
        (
            url_suggestions_one.to_dict()
            if hasattr(url_suggestions_one, "to_dict")
            else vars(url_suggestions_one)
        )
        if url_suggestions_one
        else url_suggestions_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"url_suggestions_one": url_suggestions_one},
    }
    return res


async def post_url_suggestions(
    request: Request,
    db: Session,
    raw_data: schemas.PostUrlSuggestions,
):
    audit_report_id: Union[int, float] = raw_data.audit_report_id
    original_url: str = raw_data.original_url
    suggested_url: str = raw_data.suggested_url
    reason: str = raw_data.reason
    impact_level: str = raw_data.impact_level
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "reason": reason,
        "impact_level": impact_level,
        "original_url": original_url,
        "created_at_dt": created_at_dt,
        "suggested_url": suggested_url,
        "audit_report_id": audit_report_id,
    }
    new_url_suggestions = models.UrlSuggestions(**record_to_be_added)
    db.add(new_url_suggestions)
    db.commit()
    db.refresh(new_url_suggestions)
    url_suggestions_inserted_record = new_url_suggestions.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"url_suggestions_inserted_record": url_suggestions_inserted_record},
    }
    return res


async def put_url_suggestions_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUrlSuggestionsId,
):
    id: str = raw_data.id
    audit_report_id: Union[int, float] = raw_data.audit_report_id
    original_url: str = raw_data.original_url
    suggested_url: str = raw_data.suggested_url
    reason: str = raw_data.reason
    impact_level: str = raw_data.impact_level
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.UrlSuggestions)
    query = query.filter(and_(models.UrlSuggestions.id == id))
    url_suggestions_edited_record = query.first()

    if url_suggestions_edited_record:
        for key, value in {
            "id": id,
            "reason": reason,
            "impact_level": impact_level,
            "original_url": original_url,
            "created_at_dt": created_at_dt,
            "suggested_url": suggested_url,
            "audit_report_id": audit_report_id,
        }.items():
            setattr(url_suggestions_edited_record, key, value)

        db.commit()

        db.refresh(url_suggestions_edited_record)

        url_suggestions_edited_record = (
            url_suggestions_edited_record.to_dict()
            if hasattr(url_suggestions_edited_record, "to_dict")
            else vars(url_suggestions_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"url_suggestions_edited_record": url_suggestions_edited_record},
    }
    return res


async def delete_url_suggestions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UrlSuggestions)
    query = query.filter(and_(models.UrlSuggestions.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        url_suggestions_deleted = record_to_delete.to_dict()
    else:
        url_suggestions_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"url_suggestions_deleted": url_suggestions_deleted},
    }
    return res


async def delete_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        users_deleted = record_to_delete.to_dict()
    else:
        users_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_deleted": users_deleted},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_login(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserLogin,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    oneRecord = query.first()

    oneRecord = (
        (oneRecord.to_dict() if hasattr(oneRecord, "to_dict") else vars(oneRecord))
        if oneRecord
        else oneRecord
    )

    if oneRecord:
        from passlib.hash import md5_crypt

        password_hash_mayson = oneRecord["password"]
        password_valid = md5_crypt.verify(password, password_hash_mayson)
        if password_valid:
            validated_password = True
        else:
            validated_password = False
    else:
        validated_password = False

    login_status: str = "Login initiated"

    if validated_password:

        login_status = "Login success"

    else:

        raise HTTPException(status_code=401, detail="Bad credentials.")

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """5KTp6MqjVAQBFWVOKoPnAUBhOxkF83EqBwbBbgP70bw="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    login_status = "Login successful"

    res = {
        "status": 200,
        "message": "Login successful",
        "data": {"jwt": generated_jwt, "login_status": login_status},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_me(
    request: Request,
    db: Session,
):

    # get auth header

    try:
        auth_header = request.headers.get("authorization")
        auth_header = (
            auth_header[7:]
            if auth_header and auth_header.lower().startswith("bearer ")
            else auth_header
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    import jwt

    try:
        user_profile = jwt.decode(
            auth_header,
            """5KTp6MqjVAQBFWVOKoPnAUBhOxkF83EqBwbBbgP70bw=""",
            algorithms=["HS256"],
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token.")

    # profile_data = user_profile["data"]

    try:
        profile_data = user_profile["data"]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"user_profile": profile_data},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_register(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserRegister,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    existing_record = query.first()

    existing_record = (
        (
            existing_record.to_dict()
            if hasattr(existing_record, "to_dict")
            else vars(existing_record)
        )
        if existing_record
        else existing_record
    )

    if existing_record:

        raise HTTPException(status_code=400, detail="User already exists.")
    else:
        pass

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(password)

    record_to_be_added = {"email": email, "password": encrypt_pass}
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    post_user_record = new_users.to_dict()

    res = {"status": 200, "message": "User registered successfully", "data": {}}
    return res
