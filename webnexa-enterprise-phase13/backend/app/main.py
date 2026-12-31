import re
import hmac
from datetime import date, datetime, timezone
from fastapi import Depends, FastAPI, HTTPException, Request, status
from fastapi.responses import Response
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import func, select
from sqlalchemy.orm import Session
from .config import settings
from .database import Base, engine, get_db
from .models import Lead, ContentItem, AuditLog, AdminUser, CRMClient, CRMDeal, CRMProject, CRMTask, ServicePrice, CommercialQuote, ContractRecord, InvoiceRecord, PaymentRecord, ExpenseRecord, NotificationOutbox, WorkflowEvent, TaxRule, PayrollRecord
from .rate_limit import enforce_lead_limit
from .schemas import LeadCreate, LeadCreated
from .admin_auth import issue_token, require_admin, require_permission, verify_password, hash_password, ROLE_PERMISSIONS
from .audit import record_audit
from .admin_schemas import AdminLogin, ContentCreate, LeadStatusUpdate, AdminUserCreate, AdminUserUpdate, CRMClientCreate, CRMDealCreate, CRMProjectCreate, CRMTaskCreate, ServicePriceCreate, QuoteCreate, ContractCreate, InvoiceCreate, PaymentCreate, ExpenseCreate, LeadConvertCreate, CRMTaskUpdate, NotificationCreate, TaxRuleCreate, PayrollCreate, PayrollStatusUpdate
from .admin_rate_limit import enforce_admin_login_limit
from .document_exports import quote_pdf, contract_pdf, finance_csv
from .analytics import in_date_range, currency_totals, sales_pipeline, staff_task_metrics
from .accounting import calculate_payroll

app = FastAPI(title="WEBNEXA Public & Admin API", version="1.1.0",
              description="Public lead intake and authenticated content administration.")
app.add_middleware(CORSMiddleware, allow_origins=settings.allowed_origins,
                   allow_credentials=False, allow_methods=["GET", "POST", "PATCH", "DELETE"],
                   allow_headers=["Content-Type", "Authorization"])

@app.on_event("startup")
def startup() -> None:
    settings.validate_security_settings()
    # Local development bootstrap only; production schema changes must use reviewed migrations.
    if settings.app_env.lower() != "production":
        Base.metadata.create_all(bind=engine)


@app.middleware("http")
async def security_headers(request: Request, call_next):
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    response.headers["Permissions-Policy"] = "camera=(), microphone=(), geolocation=()"
    response.headers["Cache-Control"] = "no-store" if request.url.path.startswith("/api/v1/admin") else "no-cache"
    return response

@app.get("/health")
def health():
    return {"status": "ok", "service": "webnexa-api"}

@app.post("/api/v1/leads", response_model=LeadCreated, status_code=status.HTTP_201_CREATED)
def create_lead(payload: LeadCreate, request: Request, db: Session = Depends(get_db)):
    enforce_lead_limit(request)
    if payload.website:
        return LeadCreated(id=0, status="accepted", message="Thank you. Your enquiry has been received.")
    lead = Lead(name=payload.name, contact=payload.contact, message=payload.message, language=payload.language)
    db.add(lead)
    try:
        db.commit()
        db.refresh(lead)
    except Exception:
        db.rollback()
        raise HTTPException(status_code=503, detail="Unable to save your enquiry right now.")
    return LeadCreated(id=lead.id, status=lead.status, message="Thank you. Your enquiry has been received.")



@app.get("/api/v1/content")
def public_content(kind: str | None = None, db: Session = Depends(get_db)):
    query = select(ContentItem).where(ContentItem.status == "published").order_by(ContentItem.updated_at.desc())
    if kind in {"service", "portfolio", "blog"}:
        query = query.where(ContentItem.kind == kind)
    rows = db.scalars(query).all()
    return [{"id": x.id, "kind": x.kind, "title": x.title, "slug": x.slug,
             "summary": x.summary, "body": x.body, "featured": x.featured,
             "updated_at": x.updated_at.isoformat()} for x in rows]

@app.post("/api/v1/admin/login")
def admin_login(payload: AdminLogin, request: Request, db: Session = Depends(get_db)):
    enforce_admin_login_limit(request)
    user = db.scalar(select(AdminUser).where(AdminUser.email == payload.email.lower()))
    password_ok = verify_password(payload.password, user.password_hash if user else "")
    if not user or not user.is_active or not password_ok:
        raise HTTPException(status_code=401, detail="Email or password is incorrect")
    if len(settings.admin_token_secret) < 32:
        raise HTTPException(status_code=503, detail="Admin token secret is not configured safely")
    return {"access_token": issue_token(user.id, user.email, user.role),
            "token_type": "bearer", "expires_in": settings.admin_token_ttl_seconds,
            "user": {"id": user.id, "email": user.email, "full_name": user.full_name, "role": user.role}}

@app.get("/api/v1/admin/dashboard")
def admin_dashboard(_: dict = Depends(require_permission("dashboard:read")), db: Session = Depends(get_db)):
    total = db.scalar(select(func.count(Lead.id))) or 0
    new = db.scalar(select(func.count(Lead.id)).where(Lead.status == "new")) or 0
    in_progress = db.scalar(select(func.count(Lead.id)).where(Lead.status == "in_progress")) or 0
    published = db.scalar(select(func.count(ContentItem.id)).where(ContentItem.status == "published")) or 0
    return {"leads_total": total, "leads_new": new, "leads_in_progress": in_progress,
            "content_published": published}

@app.get("/api/v1/admin/leads")
def admin_list_leads(_: dict = Depends(require_permission("leads:read")), db: Session = Depends(get_db),
                     limit: int = 50, offset: int = 0):
    limit = max(1, min(limit, 100)); offset = max(0, offset)
    rows = db.scalars(select(Lead).order_by(Lead.created_at.desc()).limit(limit).offset(offset)).all()
    return [{"id": x.id, "name": x.name, "contact": x.contact, "message": x.message,
             "language": x.language, "status": x.status, "crm_client_id": x.crm_client_id, "created_at": x.created_at.isoformat()} for x in rows]

@app.patch("/api/v1/admin/leads/{lead_id}")
def admin_update_lead(lead_id: int, payload: LeadStatusUpdate,
                      actor: dict = Depends(require_permission("leads:update")), db: Session = Depends(get_db), request: Request = None):
    lead = db.get(Lead, lead_id)
    if not lead: raise HTTPException(status_code=404, detail="Lead not found")
    lead.status = payload.status
    if request is not None: record_audit(db, request, actor, "lead.status.updated", "lead", str(lead.id))
    db.commit()
    return {"id": lead.id, "status": lead.status}

@app.get("/api/v1/admin/content")
def admin_list_content(_: dict = Depends(require_permission("content:read")), db: Session = Depends(get_db),
                       kind: str | None = None):
    query = select(ContentItem).order_by(ContentItem.updated_at.desc())
    if kind in {"service", "portfolio", "blog"}: query = query.where(ContentItem.kind == kind)
    rows = db.scalars(query).all()
    return [{"id": x.id, "kind": x.kind, "title": x.title, "slug": x.slug,
             "summary": x.summary, "body": x.body, "status": x.status,
             "featured": x.featured, "updated_at": x.updated_at.isoformat()} for x in rows]

@app.post("/api/v1/admin/content", status_code=201)
def admin_create_content(payload: ContentCreate, actor: dict = Depends(require_permission("content:create")),
                         db: Session = Depends(get_db), request: Request = None):
    if db.scalar(select(ContentItem).where(ContentItem.slug == payload.slug)):
        raise HTTPException(status_code=409, detail="Slug already exists")
    item = ContentItem(**payload.model_dump())
    db.add(item); db.flush()
    if request is not None: record_audit(db, request, actor, "content.created", "content", str(item.id))
    db.commit(); db.refresh(item)
    return {"id": item.id, "slug": item.slug, "status": item.status}

@app.patch("/api/v1/admin/content/{item_id}")
def admin_update_content(item_id: int, payload: ContentCreate, actor: dict = Depends(require_permission("content:update")),
                         db: Session = Depends(get_db), request: Request = None):
    item = db.get(ContentItem, item_id)
    if not item: raise HTTPException(status_code=404, detail="Content item not found")
    duplicate = db.scalar(select(ContentItem).where(ContentItem.slug == payload.slug, ContentItem.id != item_id))
    if duplicate: raise HTTPException(status_code=409, detail="Slug already exists")
    for key, value in payload.model_dump().items(): setattr(item, key, value)
    item.updated_at = datetime.now(timezone.utc)
    if request is not None: record_audit(db, request, actor, "content.updated", "content", str(item.id))
    db.commit()
    return {"id": item.id, "slug": item.slug, "status": item.status}

@app.delete("/api/v1/admin/content/{item_id}", status_code=204)
def admin_delete_content(item_id: int, actor: dict = Depends(require_permission("content:delete")), db: Session = Depends(get_db), request: Request = None):
    item = db.get(ContentItem, item_id)
    if not item: raise HTTPException(status_code=404, detail="Content item not found")
    if request is not None: record_audit(db, request, actor, "content.deleted", "content", str(item.id))
    db.delete(item); db.commit()


@app.get("/api/v1/admin/audit-logs")
def admin_audit_logs(_: dict = Depends(require_permission("audit:read")),
                     db: Session = Depends(get_db), limit: int = 100, offset: int = 0):
    limit = max(1, min(limit, 200)); offset = max(0, offset)
    rows = db.scalars(select(AuditLog).order_by(AuditLog.created_at.desc())
                      .limit(limit).offset(offset)).all()
    return [{"id": x.id, "actor_email": x.actor_email, "actor_role": x.actor_role,
             "action": x.action, "resource_type": x.resource_type,
             "resource_id": x.resource_id, "ip_address": x.ip_address,
             "created_at": x.created_at.isoformat()} for x in rows]


@app.get("/api/v1/admin/me")
def admin_me(actor: dict = Depends(require_permission("dashboard:read"))):
    return actor


@app.get("/api/v1/admin/users")
def admin_list_users(_: dict = Depends(require_permission("users:manage")),
                     db: Session = Depends(get_db)):
    rows = db.scalars(select(AdminUser).order_by(AdminUser.created_at.desc())).all()
    return [{"id": x.id, "email": x.email, "full_name": x.full_name, "role": x.role,
             "is_active": x.is_active, "created_at": x.created_at.isoformat()} for x in rows]


@app.post("/api/v1/admin/users", status_code=201)
def admin_create_user(payload: AdminUserCreate,
                      actor: dict = Depends(require_permission("users:manage")),
                      db: Session = Depends(get_db), request: Request = None):
    email = payload.email.lower()
    if db.scalar(select(AdminUser).where(AdminUser.email == email)):
        raise HTTPException(status_code=409, detail="An account with this email already exists")
    user = AdminUser(email=email, full_name=payload.full_name,
                     password_hash=hash_password(payload.password), role=payload.role, is_active=True)
    db.add(user); db.flush()
    if request is not None:
        record_audit(db, request, actor, "admin_user.created", "admin_user", str(user.id))
    db.commit(); db.refresh(user)
    return {"id": user.id, "email": user.email, "full_name": user.full_name,
            "role": user.role, "is_active": user.is_active}


@app.patch("/api/v1/admin/users/{user_id}")
def admin_update_user(user_id: int, payload: AdminUserUpdate,
                      actor: dict = Depends(require_permission("users:manage")),
                      db: Session = Depends(get_db), request: Request = None):
    user = db.get(AdminUser, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="Admin user not found")
    changes = payload.model_dump(exclude_unset=True)
    if user.id == actor["id"] and changes.get("is_active") is False:
        raise HTTPException(status_code=400, detail="You cannot deactivate your own account")
    if user.role == "super_admin" and changes.get("is_active") is False:
        active_admins = db.scalar(select(func.count(AdminUser.id)).where(
            AdminUser.role == "super_admin", AdminUser.is_active.is_(True))) or 0
        if active_admins <= 1:
            raise HTTPException(status_code=400, detail="At least one active super administrator is required")
    for key, value in changes.items():
        if value is not None:
            setattr(user, key, value)
    if request is not None:
        record_audit(db, request, actor, "admin_user.updated", "admin_user", str(user.id))
    db.commit()
    return {"id": user.id, "email": user.email, "role": user.role, "is_active": user.is_active}


# CRM clients
@app.get("/api/v1/admin/crm/clients")
def crm_clients(_: dict = Depends(require_permission("crm:read")), db: Session = Depends(get_db)):
    rows = db.scalars(select(CRMClient).order_by(CRMClient.created_at.desc())).all()
    return [{"id": x.id, "company_name": x.company_name, "contact_name": x.contact_name,
             "email": x.email, "phone": x.phone, "source": x.source, "notes": x.notes,
             "created_at": x.created_at.isoformat()} for x in rows]


@app.post("/api/v1/admin/crm/clients", status_code=201)
def crm_create_client(payload: CRMClientCreate,
                      actor: dict = Depends(require_permission("crm:manage")),
                      db: Session = Depends(get_db), request: Request = None):
    item = CRMClient(**payload.model_dump())
    db.add(item); db.flush()
    if request is not None: record_audit(db, request, actor, "crm.client.created", "crm_client", str(item.id))
    db.commit(); db.refresh(item)
    return {"id": item.id, "company_name": item.company_name}


# Sales pipeline
@app.get("/api/v1/admin/crm/deals")
def crm_deals(_: dict = Depends(require_permission("crm:read")), db: Session = Depends(get_db)):
    rows = db.scalars(select(CRMDeal).order_by(CRMDeal.updated_at.desc())).all()
    return [{"id": x.id, "client_id": x.client_id, "title": x.title, "stage": x.stage,
             "amount": x.amount, "currency": x.currency, "probability": x.probability,
             "owner_id": x.owner_id, "expected_close_date": x.expected_close_date,
             "notes": x.notes} for x in rows]


@app.post("/api/v1/admin/crm/deals", status_code=201)
def crm_create_deal(payload: CRMDealCreate,
                    actor: dict = Depends(require_permission("crm:manage")),
                    db: Session = Depends(get_db), request: Request = None):
    if not db.get(CRMClient, payload.client_id):
        raise HTTPException(status_code=404, detail="CRM client not found")
    if payload.owner_id and not db.get(AdminUser, payload.owner_id):
        raise HTTPException(status_code=404, detail="Assigned employee not found")
    item = CRMDeal(**payload.model_dump())
    db.add(item); db.flush()
    if request is not None: record_audit(db, request, actor, "crm.deal.created", "crm_deal", str(item.id))
    db.commit(); db.refresh(item)
    return {"id": item.id, "title": item.title, "stage": item.stage}


@app.patch("/api/v1/admin/crm/deals/{deal_id}")
def crm_update_deal(deal_id: int, payload: CRMDealCreate,
                    actor: dict = Depends(require_permission("crm:manage")),
                    db: Session = Depends(get_db), request: Request = None):
    item = db.get(CRMDeal, deal_id)
    if not item: raise HTTPException(status_code=404, detail="Deal not found")
    if not db.get(CRMClient, payload.client_id):
        raise HTTPException(status_code=404, detail="CRM client not found")
    for key, value in payload.model_dump().items(): setattr(item, key, value)
    if request is not None: record_audit(db, request, actor, "crm.deal.updated", "crm_deal", str(item.id))
    db.commit()
    return {"id": item.id, "title": item.title, "stage": item.stage}


# Project and task management
@app.get("/api/v1/admin/crm/projects")
def crm_projects(_: dict = Depends(require_permission("crm:read")), db: Session = Depends(get_db)):
    rows = db.scalars(select(CRMProject).order_by(CRMProject.created_at.desc())).all()
    return [{"id": x.id, "client_id": x.client_id, "deal_id": x.deal_id, "name": x.name,
             "description": x.description, "status": x.status, "budget": x.budget,
             "currency": x.currency, "start_date": x.start_date, "due_date": x.due_date} for x in rows]


@app.post("/api/v1/admin/crm/projects", status_code=201)
def crm_create_project(payload: CRMProjectCreate,
                       actor: dict = Depends(require_permission("crm:manage")),
                       db: Session = Depends(get_db), request: Request = None):
    if not db.get(CRMClient, payload.client_id):
        raise HTTPException(status_code=404, detail="CRM client not found")
    if payload.deal_id and not db.get(CRMDeal, payload.deal_id):
        raise HTTPException(status_code=404, detail="Deal not found")
    item = CRMProject(**payload.model_dump())
    db.add(item); db.flush()
    _workflow_event(db, "project.created", "crm_project", item.id, actor["email"],
                    f"Project created: {item.name}")
    if request is not None: record_audit(db, request, actor, "crm.project.created", "crm_project", str(item.id))
    db.commit(); db.refresh(item)
    return {"id": item.id, "name": item.name, "status": item.status}


@app.patch("/api/v1/admin/crm/projects/{project_id}")
def crm_update_project(project_id: int, payload: CRMProjectCreate,
                       actor: dict = Depends(require_permission("crm:manage")),
                       db: Session = Depends(get_db), request: Request = None):
    item = db.get(CRMProject, project_id)
    if not item: raise HTTPException(status_code=404, detail="Project not found")
    if not db.get(CRMClient, payload.client_id):
        raise HTTPException(status_code=404, detail="CRM client not found")
    for key, value in payload.model_dump().items(): setattr(item, key, value)
    if request is not None: record_audit(db, request, actor, "crm.project.updated", "crm_project", str(item.id))
    db.commit()
    return {"id": item.id, "name": item.name, "status": item.status}


@app.get("/api/v1/admin/crm/tasks")
def crm_tasks(_: dict = Depends(require_permission("crm:read")), db: Session = Depends(get_db)):
    rows = db.scalars(select(CRMTask).order_by(CRMTask.created_at.desc())).all()
    return [{"id": x.id, "project_id": x.project_id, "title": x.title,
             "description": x.description, "status": x.status, "priority": x.priority,
             "assignee_id": x.assignee_id, "due_date": x.due_date} for x in rows]


@app.post("/api/v1/admin/crm/tasks", status_code=201)
def crm_create_task(payload: CRMTaskCreate,
                    actor: dict = Depends(require_permission("crm:manage")),
                    db: Session = Depends(get_db), request: Request = None):
    if not db.get(CRMProject, payload.project_id):
        raise HTTPException(status_code=404, detail="Project not found")
    if payload.assignee_id and not db.get(AdminUser, payload.assignee_id):
        raise HTTPException(status_code=404, detail="Assigned employee not found")
    item = CRMTask(**payload.model_dump())
    db.add(item); db.flush()
    _workflow_event(db, "task.created", "crm_task", item.id, actor["email"],
                    f"Task created: {item.title}")
    if item.assignee_id:
        employee = db.get(AdminUser, item.assignee_id)
        if employee and employee.is_active:
            _queue_notification(db, "email", employee.email, f"WEBNEXA: yangi vazifa — {item.title}",
                                f"Sizga yangi vazifa biriktirildi: {item.title}. Muddat: {item.due_date or 'Belgilanmagan'}.",
                                "crm_task", item.id)
    if request is not None: record_audit(db, request, actor, "crm.task.created", "crm_task", str(item.id))
    db.commit(); db.refresh(item)
    return {"id": item.id, "title": item.title, "status": item.status}


@app.patch("/api/v1/admin/crm/tasks/{task_id}")
def crm_update_task(task_id: int, payload: CRMTaskCreate,
                    actor: dict = Depends(require_permission("crm:manage")),
                    db: Session = Depends(get_db), request: Request = None):
    item = db.get(CRMTask, task_id)
    if not item: raise HTTPException(status_code=404, detail="Task not found")
    if not db.get(CRMProject, payload.project_id):
        raise HTTPException(status_code=404, detail="Project not found")
    for key, value in payload.model_dump().items(): setattr(item, key, value)
    if request is not None: record_audit(db, request, actor, "crm.task.updated", "crm_task", str(item.id))
    db.commit()
    return {"id": item.id, "title": item.title, "status": item.status}


# Commercial and finance management (Phase 9)
def _finance_row(x, fields):
    return {field: getattr(x, field) for field in fields} | {"created_at": x.created_at.isoformat()}

@app.get("/api/v1/admin/finance/summary")
def finance_summary(_: dict = Depends(require_permission("crm:read")), db: Session = Depends(get_db)):
    invoices = db.scalars(select(InvoiceRecord)).all()
    payments = db.scalars(select(PaymentRecord)).all()
    expenses = db.scalars(select(ExpenseRecord)).all()
    def totals(rows):
        out = {}
        for row in rows: out[row.currency] = out.get(row.currency, 0) + row.amount
        return out
    paid_by_invoice = {}
    for payment in payments: paid_by_invoice[payment.invoice_id] = paid_by_invoice.get(payment.invoice_id, 0) + payment.amount
    outstanding = {}
    for invoice in invoices:
        if invoice.status != "void": outstanding[invoice.currency] = outstanding.get(invoice.currency, 0) + max(0, invoice.amount - paid_by_invoice.get(invoice.id, 0))
    return {"invoiced": totals([x for x in invoices if x.status != "void"]), "received": totals(payments),
            "expenses": totals(expenses), "outstanding": outstanding,
            "counts": {"services": db.scalar(select(func.count(ServicePrice.id))) or 0,
                       "quotes": db.scalar(select(func.count(CommercialQuote.id))) or 0,
                       "contracts": db.scalar(select(func.count(ContractRecord.id))) or 0,
                       "invoices": len(invoices), "payments": len(payments), "expenses": len(expenses)}}

@app.get("/api/v1/admin/finance/services")
def finance_services(_: dict = Depends(require_permission("crm:read")), db: Session = Depends(get_db)):
    rows = db.scalars(select(ServicePrice).order_by(ServicePrice.created_at.desc())).all()
    return [_finance_row(x, ["id", "name", "description", "unit", "price", "currency", "is_active"]) for x in rows]

@app.post("/api/v1/admin/finance/services", status_code=201)
def finance_create_service(payload: ServicePriceCreate, actor: dict = Depends(require_permission("crm:manage")), db: Session = Depends(get_db), request: Request = None):
    item = ServicePrice(**payload.model_dump()); db.add(item); db.flush()
    if request is not None: record_audit(db, request, actor, "finance.service.created", "service_price", str(item.id))
    db.commit(); db.refresh(item)
    return {"id": item.id, "name": item.name}

@app.get("/api/v1/admin/finance/quotes")
def finance_quotes(_: dict = Depends(require_permission("crm:read")), db: Session = Depends(get_db)):
    rows = db.scalars(select(CommercialQuote).order_by(CommercialQuote.created_at.desc())).all()
    return [_finance_row(x, ["id", "quote_number", "client_id", "title", "amount", "currency", "status", "valid_until", "notes"]) for x in rows]

@app.post("/api/v1/admin/finance/quotes", status_code=201)
def finance_create_quote(payload: QuoteCreate, actor: dict = Depends(require_permission("crm:manage")), db: Session = Depends(get_db), request: Request = None):
    if not db.get(CRMClient, payload.client_id): raise HTTPException(status_code=404, detail="CRM client not found")
    if db.scalar(select(CommercialQuote).where(CommercialQuote.quote_number == payload.quote_number)): raise HTTPException(status_code=409, detail="Quote number already exists")
    item = CommercialQuote(**payload.model_dump()); db.add(item); db.flush()
    if request is not None: record_audit(db, request, actor, "finance.quote.created", "quote", str(item.id))
    db.commit(); db.refresh(item); return {"id": item.id, "quote_number": item.quote_number}

@app.get("/api/v1/admin/finance/contracts")
def finance_contracts(_: dict = Depends(require_permission("crm:read")), db: Session = Depends(get_db)):
    rows = db.scalars(select(ContractRecord).order_by(ContractRecord.created_at.desc())).all()
    return [_finance_row(x, ["id", "contract_number", "client_id", "project_id", "title", "amount", "currency", "status", "signed_date", "file_reference"]) for x in rows]

@app.post("/api/v1/admin/finance/contracts", status_code=201)
def finance_create_contract(payload: ContractCreate, actor: dict = Depends(require_permission("crm:manage")), db: Session = Depends(get_db), request: Request = None):
    if not db.get(CRMClient, payload.client_id): raise HTTPException(status_code=404, detail="CRM client not found")
    if payload.project_id and not db.get(CRMProject, payload.project_id): raise HTTPException(status_code=404, detail="Project not found")
    if db.scalar(select(ContractRecord).where(ContractRecord.contract_number == payload.contract_number)): raise HTTPException(status_code=409, detail="Contract number already exists")
    item = ContractRecord(**payload.model_dump()); db.add(item); db.flush()
    if request is not None: record_audit(db, request, actor, "finance.contract.created", "contract", str(item.id))
    db.commit(); db.refresh(item); return {"id": item.id, "contract_number": item.contract_number}

@app.get("/api/v1/admin/finance/invoices")
def finance_invoices(_: dict = Depends(require_permission("crm:read")), db: Session = Depends(get_db)):
    rows = db.scalars(select(InvoiceRecord).order_by(InvoiceRecord.created_at.desc())).all()
    result = []
    for x in rows:
        paid = db.scalar(select(func.coalesce(func.sum(PaymentRecord.amount), 0)).where(PaymentRecord.invoice_id == x.id)) or 0
        result.append(_finance_row(x, ["id", "invoice_number", "client_id", "project_id", "amount", "currency", "status", "issued_date", "due_date"]) | {"paid_amount": paid, "balance": max(0, x.amount-paid)})
    return result

@app.post("/api/v1/admin/finance/invoices", status_code=201)
def finance_create_invoice(payload: InvoiceCreate, actor: dict = Depends(require_permission("crm:manage")), db: Session = Depends(get_db), request: Request = None):
    if not db.get(CRMClient, payload.client_id): raise HTTPException(status_code=404, detail="CRM client not found")
    if payload.project_id and not db.get(CRMProject, payload.project_id): raise HTTPException(status_code=404, detail="Project not found")
    if db.scalar(select(InvoiceRecord).where(InvoiceRecord.invoice_number == payload.invoice_number)): raise HTTPException(status_code=409, detail="Invoice number already exists")
    item = InvoiceRecord(**payload.model_dump()); db.add(item); db.flush()
    if request is not None: record_audit(db, request, actor, "finance.invoice.created", "invoice", str(item.id))
    db.commit(); db.refresh(item); return {"id": item.id, "invoice_number": item.invoice_number}

@app.get("/api/v1/admin/finance/payments")
def finance_payments(_: dict = Depends(require_permission("crm:read")), db: Session = Depends(get_db)):
    rows = db.scalars(select(PaymentRecord).order_by(PaymentRecord.created_at.desc())).all()
    return [_finance_row(x, ["id", "invoice_id", "amount", "currency", "method", "reference", "paid_date"]) for x in rows]

@app.post("/api/v1/admin/finance/payments", status_code=201)
def finance_create_payment(payload: PaymentCreate, actor: dict = Depends(require_permission("crm:manage")), db: Session = Depends(get_db), request: Request = None):
    invoice = db.get(InvoiceRecord, payload.invoice_id)
    if not invoice: raise HTTPException(status_code=404, detail="Invoice not found")
    if invoice.currency != payload.currency: raise HTTPException(status_code=422, detail="Payment currency must match invoice currency")
    paid = db.scalar(select(func.coalesce(func.sum(PaymentRecord.amount), 0)).where(PaymentRecord.invoice_id == invoice.id)) or 0
    if paid + payload.amount > invoice.amount: raise HTTPException(status_code=422, detail="Payment exceeds invoice balance")
    item = PaymentRecord(**payload.model_dump()); db.add(item); db.flush()
    invoice.status = "paid" if paid + payload.amount == invoice.amount else "partially_paid"
    if request is not None: record_audit(db, request, actor, "finance.payment.created", "payment", str(item.id))
    db.commit(); db.refresh(item); return {"id": item.id, "invoice_status": invoice.status}

@app.get("/api/v1/admin/finance/expenses")
def finance_expenses(_: dict = Depends(require_permission("crm:read")), db: Session = Depends(get_db)):
    rows = db.scalars(select(ExpenseRecord).order_by(ExpenseRecord.created_at.desc())).all()
    return [_finance_row(x, ["id", "project_id", "category", "description", "amount", "currency", "expense_date"]) for x in rows]

@app.post("/api/v1/admin/finance/expenses", status_code=201)
def finance_create_expense(payload: ExpenseCreate, actor: dict = Depends(require_permission("crm:manage")), db: Session = Depends(get_db), request: Request = None):
    if payload.project_id and not db.get(CRMProject, payload.project_id): raise HTTPException(status_code=404, detail="Project not found")
    item = ExpenseRecord(**payload.model_dump()); db.add(item); db.flush()
    if request is not None: record_audit(db, request, actor, "finance.expense.created", "expense", str(item.id))
    db.commit(); db.refresh(item); return {"id": item.id}


# Workflow orchestration helpers (Phase 11)
def _workflow_event(db: Session, event_type: str, entity_type: str, entity_id: str,
                    actor_email: str, summary: str = ""):
    db.add(WorkflowEvent(event_type=event_type, entity_type=entity_type,
                         entity_id=str(entity_id), actor_email=actor_email,
                         summary=summary[:500]))


def _queue_notification(db: Session, channel: str, recipient: str, subject: str,
                        body: str, related_type: str = "", related_id: str = ""):
    # Queue only. A provider worker must be configured before anything is transmitted.
    item = NotificationOutbox(channel=channel, recipient=recipient, subject=subject,
                              body=body, status="queued", related_type=related_type,
                              related_id=str(related_id))
    db.add(item)
    return item


# Document generation and finance exports (Phase 10)
@app.get("/api/v1/admin/finance/quotes/{quote_id}/pdf")
def finance_quote_pdf(quote_id: int, actor: dict = Depends(require_permission("crm:read")),
                      db: Session = Depends(get_db)):
    quote = db.get(CommercialQuote, quote_id)
    if not quote:
        raise HTTPException(status_code=404, detail="Quote not found")
    client = db.get(CRMClient, quote.client_id)
    if not client:
        raise HTTPException(status_code=409, detail="Quote client record is missing")
    content = quote_pdf(quote, client)
    return Response(content=content, media_type="application/pdf",
                    headers={"Content-Disposition": f'attachment; filename="WEBNEXA-Quote-{quote.quote_number}.pdf"'})


@app.get("/api/v1/admin/finance/contracts/{contract_id}/pdf")
def finance_contract_pdf(contract_id: int, actor: dict = Depends(require_permission("crm:read")),
                         db: Session = Depends(get_db)):
    contract = db.get(ContractRecord, contract_id)
    if not contract:
        raise HTTPException(status_code=404, detail="Contract not found")
    client = db.get(CRMClient, contract.client_id)
    if not client:
        raise HTTPException(status_code=409, detail="Contract client record is missing")
    project = db.get(CRMProject, contract.project_id) if contract.project_id else None
    content = contract_pdf(contract, client, project)
    return Response(content=content, media_type="application/pdf",
                    headers={"Content-Disposition": f'attachment; filename="WEBNEXA-Contract-{contract.contract_number}.pdf"'})


@app.get("/api/v1/admin/finance/reports/export.csv")
def finance_export_csv(actor: dict = Depends(require_permission("crm:read")),
                       db: Session = Depends(get_db)):
    invoices = db.scalars(select(InvoiceRecord).order_by(InvoiceRecord.issued_date)).all()
    payments = db.scalars(select(PaymentRecord).order_by(PaymentRecord.paid_date)).all()
    expenses = db.scalars(select(ExpenseRecord).order_by(ExpenseRecord.expense_date)).all()
    clients = db.scalars(select(CRMClient)).all()
    content = finance_csv(invoices, payments, expenses, clients)
    return Response(content=content, media_type="text/csv; charset=utf-8",
                    headers={"Content-Disposition": 'attachment; filename="WEBNEXA-Finance-Report.csv"'})




# Configurable tax parameters and payroll register (Phase 13)
@app.get("/api/v1/admin/accounting/tax-rules")
def list_tax_rules(actor: dict = Depends(require_permission("finance:read")), db: Session = Depends(get_db)):
    return db.scalars(select(TaxRule).order_by(TaxRule.code)).all()

@app.post("/api/v1/admin/accounting/tax-rules", status_code=201)
def create_tax_rule(payload: TaxRuleCreate, actor: dict = Depends(require_permission("finance:manage")),
                    db: Session = Depends(get_db)):
    if payload.effective_from and payload.effective_to and payload.effective_from > payload.effective_to:
        raise HTTPException(status_code=422, detail="effective_from must not be after effective_to")
    if db.scalar(select(TaxRule).where(TaxRule.code == payload.code)):
        raise HTTPException(status_code=409, detail="Tax rule code already exists")
    item = TaxRule(**payload.model_dump()); db.add(item); db.flush()
    record_audit(db, actor, "tax_rule.create", "tax_rule", str(item.id), payload.model_dump())
    db.commit(); db.refresh(item); return item

@app.get("/api/v1/admin/accounting/employees")
def list_payroll_employees(actor: dict = Depends(require_permission("payroll:read")),
                           db: Session = Depends(get_db)):
    users = db.scalars(select(AdminUser).where(AdminUser.is_active.is_(True)).order_by(AdminUser.full_name)).all()
    return [{"id": user.id, "full_name": user.full_name, "role": user.role} for user in users]

@app.get("/api/v1/admin/accounting/payroll")
def list_payroll(period: str | None = None, actor: dict = Depends(require_permission("payroll:read")),
                 db: Session = Depends(get_db)):
    query = select(PayrollRecord).order_by(PayrollRecord.period.desc(), PayrollRecord.id.desc())
    if period:
        if not re.fullmatch(r"\\d{4}-(0[1-9]|1[0-2])", period):
            raise HTTPException(status_code=422, detail="period must use YYYY-MM")
        query = query.where(PayrollRecord.period == period)
    return db.scalars(query).all()

@app.post("/api/v1/admin/accounting/payroll", status_code=201)
def create_payroll(payload: PayrollCreate, actor: dict = Depends(require_permission("payroll:manage")),
                   db: Session = Depends(get_db)):
    employee = db.get(AdminUser, payload.employee_id)
    if not employee or not employee.is_active:
        raise HTTPException(status_code=404, detail="Active employee account not found")
    if db.scalar(select(PayrollRecord).where(
        PayrollRecord.employee_id == payload.employee_id, PayrollRecord.period == payload.period)):
        raise HTTPException(status_code=409, detail="Payroll record already exists for this employee and period")
    try:
        calculated = calculate_payroll(payload.base_salary, payload.bonus, payload.other_deductions,
                                       payload.income_tax_bps, payload.employer_contribution_bps)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc))
    item = PayrollRecord(employee_id=payload.employee_id, period=payload.period, currency="UZS",
        base_salary=payload.base_salary, bonus=payload.bonus, other_deductions=payload.other_deductions,
        income_tax_bps=payload.income_tax_bps, employer_contribution_bps=payload.employer_contribution_bps,
        **calculated, status="draft", notes=payload.notes)
    db.add(item); db.flush()
    record_audit(db, actor, "payroll.create", "payroll", str(item.id),
                 {"employee_id": item.employee_id, "period": item.period, "gross_pay": gross})
    db.commit(); db.refresh(item); return item

@app.patch("/api/v1/admin/accounting/payroll/{payroll_id}")
def update_payroll_status(payroll_id: int, payload: PayrollStatusUpdate,
                          actor: dict = Depends(require_permission("payroll:manage")),
                          db: Session = Depends(get_db)):
    item = db.get(PayrollRecord, payroll_id)
    if not item: raise HTTPException(status_code=404, detail="Payroll record not found")
    allowed = {"draft": {"approved"}, "approved": {"paid"}, "paid": set()}
    if payload.status != item.status and payload.status not in allowed[item.status]:
        raise HTTPException(status_code=409, detail="Invalid payroll status transition")
    item.status = payload.status
    record_audit(db, actor, "payroll.status", "payroll", str(item.id), {"status": item.status})
    db.commit(); db.refresh(item); return item

@app.get("/api/v1/admin/accounting/cash-flow")
def accounting_cash_flow(actor: dict = Depends(require_permission("finance:read")),
                         db: Session = Depends(get_db)):
    payments = db.scalars(select(PaymentRecord)).all()
    expenses = db.scalars(select(ExpenseRecord)).all()
    def aggregate(rows, amount_attr):
        totals = {}
        for row in rows:
            currency = (row.currency or "UNK").upper()
            totals[currency] = totals.get(currency, 0) + int(getattr(row, amount_attr) or 0)
        return [{"currency": c, "amount": amount} for c, amount in sorted(totals.items())]
    received, spent = aggregate(payments, "amount"), aggregate(expenses, "amount")
    by_currency = {}
    for row in received: by_currency.setdefault(row["currency"], {})["received"] = row["amount"]
    for row in spent: by_currency.setdefault(row["currency"], {})["expenses"] = row["amount"]
    return [{"currency": c, "received": v.get("received", 0), "expenses": v.get("expenses", 0),
             "net_cash_flow": v.get("received", 0)-v.get("expenses", 0)}
            for c, v in sorted(by_currency.items())]

# Enterprise analytics and KPI reporting (Phase 12)
@app.get("/api/v1/admin/analytics/overview")
def analytics_overview(from_date: date | None = None, to_date: date | None = None,
                       actor: dict = Depends(require_permission("crm:read")),
                       db: Session = Depends(get_db)):
    if from_date and to_date and from_date > to_date:
        raise HTTPException(status_code=422, detail="from_date must be on or before to_date")
    start = from_date
    end = to_date
    leads_all = db.scalars(select(Lead)).all()
    leads = [x for x in leads_all if in_date_range(x.created_at.isoformat(), start, end)]
    deals_all = db.scalars(select(CRMDeal)).all()
    deals = [x for x in deals_all if in_date_range(x.created_at.isoformat(), start, end)]
    projects = db.scalars(select(CRMProject)).all()
    tasks_all = db.scalars(select(CRMTask)).all()
    tasks = [x for x in tasks_all if in_date_range(x.created_at.isoformat(), start, end)]
    invoices_all = db.scalars(select(InvoiceRecord)).all()
    invoices = [x for x in invoices_all if in_date_range(x.issued_date or x.created_at.isoformat(), start, end)]
    payments_all = db.scalars(select(PaymentRecord)).all()
    payments = [x for x in payments_all if in_date_range(x.paid_date or x.created_at.isoformat(), start, end)]
    expenses_all = db.scalars(select(ExpenseRecord)).all()
    expenses = [x for x in expenses_all if in_date_range(x.expense_date or x.created_at.isoformat(), start, end)]
    users = db.scalars(select(AdminUser).where(AdminUser.is_active.is_(True))).all()

    lead_total = len(leads)
    converted = sum(1 for x in leads if x.crm_client_id is not None or x.status == "won")
    lost = sum(1 for x in leads if x.status == "lost")
    open_count = sum(1 for x in leads if x.status in {"new", "in_progress"})
    closed = converted + lost
    won_deals = sum(1 for x in deals if x.stage.lower() in {"won", "closed_won"})
    lost_deals = sum(1 for x in deals if x.stage.lower() in {"lost", "closed_lost"})
    closed_deals = won_deals + lost_deals

    payment_totals = currency_totals(payments)
    expense_totals = currency_totals(expenses)
    invoice_totals = currency_totals(invoices)
    paid_by_invoice = {}
    for payment in payments_all:
        paid_by_invoice[payment.invoice_id] = paid_by_invoice.get(payment.invoice_id, 0) + int(payment.amount or 0)
    outstanding = {}
    for invoice in invoices:
        remaining = max(0, int(invoice.amount or 0) - paid_by_invoice.get(invoice.id, 0))
        currency = (invoice.currency or "UNK").upper()
        item = outstanding.setdefault(currency, {"count": 0, "amount": 0})
        if remaining:
            item["count"] += 1
            item["amount"] += remaining

    project_finance = {}
    paid_by_currency = {x["currency"]: x["amount"] for x in payment_totals}
    expense_by_currency = {x["currency"]: x["amount"] for x in expense_totals}
    for project in projects:
        currency = (project.currency or "UNK").upper()
        if project.id not in project_finance:
            project_finance[project.id] = {"project_id": project.id, "name": project.name,
                "currency": currency, "budget": int(project.budget or 0),
                "attributed_expenses": 0, "attributed_payments": 0}
    for expense in expenses:
        if expense.project_id in project_finance and (expense.currency or "UNK").upper() == project_finance[expense.project_id]["currency"]:
            project_finance[expense.project_id]["attributed_expenses"] += int(expense.amount or 0)
    # Only payments whose invoice explicitly references a project are attributed.
    invoice_project = {x.id: x.project_id for x in invoices_all}
    for payment in payments:
        project_id = invoice_project.get(payment.invoice_id)
        if project_id in project_finance and (payment.currency or "UNK").upper() == project_finance[project_id]["currency"]:
            project_finance[project_id]["attributed_payments"] += int(payment.amount or 0)
    for item in project_finance.values():
        item["cash_margin"] = item["attributed_payments"] - item["attributed_expenses"]

    today = datetime.now(timezone.utc).date()
    return {
        "period": {"from_date": start.isoformat() if start else None, "to_date": end.isoformat() if end else None},
        "leads": {"total": lead_total, "new": sum(1 for x in leads if x.status == "new"),
                  "in_progress": sum(1 for x in leads if x.status == "in_progress"),
                  "converted": converted, "lost": lost, "open": open_count,
                  "conversion_rate": round(converted / lead_total * 100, 2) if lead_total else 0},
        "deals": {"total": len(deals), "won": won_deals, "lost": lost_deals,
                  "win_rate": round(won_deals / closed_deals * 100, 2) if closed_deals else 0,
                  "pipeline": sales_pipeline(deals)},
        "finance": {"payments": payment_totals, "expenses": expense_totals,
                    "invoices_issued": invoice_totals,
                    "outstanding_invoices": [{"currency": k, **v} for k, v in sorted(outstanding.items())]},
        "projects": {"active": sum(1 for x in projects if x.status not in {"done", "completed", "cancelled"}),
                     "overdue": sum(1 for x in projects if x.status not in {"done", "completed", "cancelled"} and x.due_date and x.due_date < today.isoformat()),
                     "financials": list(project_finance.values())},
        "staff_workload": staff_task_metrics(users, tasks_all, today),
        "tasks": {"in_period": len(tasks), "completed_in_period": sum(1 for x in tasks if x.status == "done"),
                  "overdue_current": sum(1 for x in tasks_all if x.status != "done" and x.due_date and x.due_date < today.isoformat())}
    }

# Operations overview and workflow automation (Phase 11)
@app.get("/api/v1/admin/operations/overview")
def operations_overview(_: dict = Depends(require_permission("crm:read")),
                        db: Session = Depends(get_db)):
    today = datetime.now(timezone.utc).date().isoformat()
    projects = db.scalars(select(CRMProject)).all()
    tasks = db.scalars(select(CRMTask)).all()
    open_leads = db.scalar(select(func.count(Lead.id)).where(Lead.status.in_(["new", "in_progress"]))) or 0
    overdue_tasks = [t for t in tasks if t.status != "done" and t.due_date and t.due_date < today]
    due_soon_tasks = [t for t in tasks if t.status != "done" and t.due_date and today <= t.due_date <=
                      (datetime.now(timezone.utc).date() + __import__("datetime").timedelta(days=7)).isoformat()]
    queued = db.scalar(select(func.count(NotificationOutbox.id)).where(NotificationOutbox.status == "queued")) or 0
    stage_groups = {}
    for deal in db.scalars(select(CRMDeal)).all():
        key = (deal.stage, deal.currency)
        group = stage_groups.setdefault(key, {"count": 0, "amount": 0})
        group["count"] += 1
        group["amount"] += deal.amount
    return {
        "open_leads": open_leads,
        "projects_active": sum(1 for p in projects if p.status == "active"),
        "projects_overdue": sum(1 for p in projects if p.status not in ("completed", "cancelled") and p.due_date and p.due_date < today),
        "tasks_overdue": len(overdue_tasks),
        "tasks_due_soon": len(due_soon_tasks),
        "notifications_queued": queued,
        "sales_pipeline": [{"stage": stage, "currency": currency, **values}
                           for (stage, currency), values in sorted(stage_groups.items())],
        "overdue_task_items": [{"id": t.id, "title": t.title, "project_id": t.project_id,
                                "due_date": t.due_date, "priority": t.priority} for t in overdue_tasks[:50]],
        "due_soon_task_items": [{"id": t.id, "title": t.title, "project_id": t.project_id,
                                "due_date": t.due_date, "priority": t.priority} for t in due_soon_tasks[:50]],
    }


@app.post("/api/v1/admin/leads/{lead_id}/convert", status_code=201)
def convert_lead_to_client(lead_id: int, payload: LeadConvertCreate,
                           actor: dict = Depends(require_permission("leads:convert")),
                           db: Session = Depends(get_db), request: Request = None):
    lead = db.get(Lead, lead_id)
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")
    if lead.crm_client_id:
        client = db.get(CRMClient, lead.crm_client_id)
        if client:
            return {"client_id": client.id, "company_name": client.company_name,
                    "already_converted": True}
    company = payload.company_name or lead.name
    contact_name = payload.contact_name or lead.name
    email = lead.contact if "@" in lead.contact else ""
    phone = "" if email else lead.contact
    client = CRMClient(company_name=company, contact_name=contact_name, email=email,
                       phone=phone, source=payload.source, notes=lead.message)
    db.add(client); db.flush()
    lead.crm_client_id = client.id
    lead.status = "won"
    deal = None
    if payload.create_deal:
        deal = CRMDeal(client_id=client.id, title=payload.deal_title or f"Website enquiry: {lead.name}",
                       stage="qualified", amount=payload.deal_amount, currency=payload.currency,
                       probability=30, notes=f"Converted from lead #{lead.id}")
        db.add(deal); db.flush()
    _workflow_event(db, "lead.converted", "lead", lead.id, actor["email"],
                    f"Lead #{lead.id} converted to client #{client.id}")
    if email:
        _queue_notification(db, "email", email, "WEBNEXA: murojaatingiz qabul qilindi",
                            "Murojaatingiz CRM tizimiga qabul qilindi. Mutaxassisimiz siz bilan bog‘lanadi.",
                            "crm_client", client.id)
    if request is not None:
        record_audit(db, request, actor, "lead.converted", "lead", str(lead.id))
    db.commit()
    return {"client_id": client.id, "company_name": client.company_name,
            "deal_id": deal.id if deal else None, "already_converted": False}


@app.patch("/api/v1/admin/crm/tasks/{task_id}/assignment")
def update_task_assignment(task_id: int, payload: CRMTaskUpdate,
                           actor: dict = Depends(require_permission("crm:manage")),
                           db: Session = Depends(get_db), request: Request = None):
    task = db.get(CRMTask, task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    changes = payload.model_dump(exclude_unset=True)
    if "assignee_id" in changes and changes["assignee_id"] is not None:
        employee = db.get(AdminUser, changes["assignee_id"])
        if not employee or not employee.is_active:
            raise HTTPException(status_code=404, detail="Active assigned employee not found")
    old_assignee = task.assignee_id
    for key, value in changes.items():
        setattr(task, key, value)
    if task.assignee_id and task.assignee_id != old_assignee:
        employee = db.get(AdminUser, task.assignee_id)
        _workflow_event(db, "task.assigned", "crm_task", task.id, actor["email"],
                        f"Task assigned to {employee.email}")
        _queue_notification(db, "email", employee.email, f"WEBNEXA: yangi vazifa — {task.title}",
                            f"Sizga yangi vazifa biriktirildi: {task.title}. Muddat: {task.due_date or 'Belgilanmagan'}.",
                            "crm_task", task.id)
    if request is not None:
        record_audit(db, request, actor, "crm.task.assignment_updated", "crm_task", str(task.id))
    db.commit()
    return {"id": task.id, "assignee_id": task.assignee_id, "status": task.status}


@app.get("/api/v1/admin/operations/notifications")
def operations_notifications(_: dict = Depends(require_permission("crm:read")),
                             db: Session = Depends(get_db)):
    rows = db.scalars(select(NotificationOutbox).order_by(NotificationOutbox.created_at.desc()).limit(100)).all()
    return [{"id": x.id, "channel": x.channel, "recipient": x.recipient, "subject": x.subject,
             "body": x.body, "status": x.status, "related_type": x.related_type,
             "related_id": x.related_id, "created_at": x.created_at.isoformat()} for x in rows]


@app.post("/api/v1/admin/operations/notifications", status_code=201)
def operations_queue_notification(payload: NotificationCreate,
                                  actor: dict = Depends(require_permission("crm:manage")),
                                  db: Session = Depends(get_db), request: Request = None):
    item = _queue_notification(db, payload.channel, payload.recipient, payload.subject, payload.body)
    _workflow_event(db, "notification.queued", "notification", "pending", actor["email"],
                    f"{payload.channel} notification queued")
    if request is not None:
        record_audit(db, request, actor, "notification.queued", "notification", "pending")
    db.commit(); db.refresh(item)
    return {"id": item.id, "status": item.status,
            "message": "Queued locally; no external message was sent."}


@app.get("/api/v1/admin/crm/assignees")
def crm_assignees(_: dict = Depends(require_permission("crm:read")), db: Session = Depends(get_db)):
    rows = db.scalars(select(AdminUser).where(AdminUser.is_active.is_(True)).order_by(AdminUser.full_name)).all()
    return [{"id": x.id, "full_name": x.full_name, "email": x.email, "role": x.role} for x in rows]
