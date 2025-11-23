from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.openapi.docs import get_swagger_ui_html, get_redoc_html
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
import datetime
import os

from backend.services.risk_engine import RiskEngine, Order, CarrierPerformance, ExternalSignals, RiskResult, RiskConfig
from backend.services.policy_engine import PolicyEngine, MitigationOption, MitigationDecision, PolicyConfig
from backend.services.llm_prescriptive_client import LLMPrescriptiveClient, PrescriptiveContext, LLMOptionsResult

from fastapi.openapi.docs import get_swagger_ui_html, get_redoc_html

app = FastAPI(docs_url=None, redoc_url=None, openapi_url="/api/openapi.json")

# Setup Templates and Static Files
# Ensure directories exist
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEMPLATES_DIR = os.path.join(BASE_DIR, "templates")
STATIC_DIR = os.path.join(BASE_DIR, "static")

app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")
templates = Jinja2Templates(directory=TEMPLATES_DIR)

# --- Custom Docs Endpoints ---
@app.get("/docs", response_class=HTMLResponse)
def custom_swagger_ui(request: Request):
    return templates.TemplateResponse("docs.html", {"request": request, "active_page": "docs"})

@app.get("/api/docs", include_in_schema=False)
def raw_swagger_ui():
    return get_swagger_ui_html(
        openapi_url=app.openapi_url,
        title=app.title + " - Swagger UI",
        oauth2_redirect_url=app.swagger_ui_oauth2_redirect_url,
        swagger_js_url="https://cdn.jsdelivr.net/npm/swagger-ui-dist@5/swagger-ui-bundle.js",
        swagger_css_url="https://cdn.jsdelivr.net/npm/swagger-ui-dist@5/swagger-ui.css",
    )

@app.get("/redoc", include_in_schema=False)
def redoc_html():
    return get_redoc_html(
        openapi_url=app.openapi_url,
        title=app.title + " - ReDoc",
        redoc_js_url="https://cdn.jsdelivr.net/npm/redoc@next/bundles/redoc.standalone.js",
    )

# Singletons
risk_engine = RiskEngine()
policy_engine = PolicyEngine()
llm_client = LLMPrescriptiveClient(system_prompt="You are a supply chain expert.")

# --- Pydantic Models for API ---

class OrderIn(BaseModel):
    order_id: str
    customer_type: str
    destination: str
    promised_date: str
    ship_date: str
    current_carrier: str
    value: float

class CarrierIn(BaseModel):
    name: str
    reliability: float
    avg_lead_time_days: float
    cost_multiplier: float = 1.0

class ExternalSignalsIn(BaseModel):
    weather_severity: float
    traffic_severity: float
    route_disruption: bool = False

class EvaluateRiskRequest(BaseModel):
    order: OrderIn
    carrier: CarrierIn
    signals: ExternalSignalsIn

class MitigationOptionIn(BaseModel):
    type: str
    eta_days: float
    cost_change_pct: float
    carrier: str
    warehouse: str
    action: str
    reason: str

    def to_dataclass(self) -> MitigationOption:
        return MitigationOption(
            type=self.type,
            eta_days=self.eta_days,
            cost_change_pct=self.cost_change_pct,
            carrier=self.carrier,
            warehouse=self.warehouse,
            action=self.action,
            reason=self.reason
        )

class DecidePolicyRequestSafe(BaseModel):
    customer_type: str
    llm_confidence: float
    options: List[MitigationOptionIn]

class PlanPrescriptiveRequest(BaseModel):
    order: OrderIn
    risk: Dict[str, Any]
    carriers: List[Dict[str, Any]]
    warehouses: List[Dict[str, Any]]

class DestinationRequest(BaseModel):
    destination: str

class ExecuteActionRequest(BaseModel):
    order_id: str
    selected_option: MitigationOptionIn

class AuditLogRequest(BaseModel):
    event: str
    details: Dict[str, Any]

# --- Helper Data Functions ---
def _get_active_orders_data():
    return [
        {
            "order_id": "AC-1001",
            "customer_type": "VIP",
            "destination": "Mumbai",
            "promised_date": "2023-11-01",
            "ship_date": "2023-10-28",
            "current_carrier": "OceanLine",
            "value": 50000.0
        },
        {
            "order_id": "AC-1002",
            "customer_type": "STANDARD",
            "destination": "London",
            "promised_date": "2023-11-05",
            "ship_date": "2023-10-30",
            "current_carrier": "TruckCo",
            "value": 5000.0
        }
    ]

def _get_reference_data_internal():
    return {
        "carriers": [
            {"name": "OceanLine", "reliability": 0.8, "avg_lead_time_days": 15.0, "cost_multiplier": 0.8},
            {"name": "AirExpress", "reliability": 0.98, "avg_lead_time_days": 2.0, "cost_multiplier": 2.5},
            {"name": "TruckCo", "reliability": 0.9, "avg_lead_time_days": 5.0, "cost_multiplier": 1.0}
        ],
        "warehouses": [
            {"name": "Mumbai-WH", "location": "Mumbai"},
            {"name": "London-WH", "location": "London"},
            {"name": "NYC-WH", "location": "New York"}
        ]
    }

# --- UI Endpoints ---

@app.get("/", response_class=HTMLResponse)
def root(request: Request):
    return templates.TemplateResponse("landing.html", {"request": request})

@app.get("/dashboard", response_class=HTMLResponse)
def dashboard(request: Request):
    return templates.TemplateResponse("dashboard.html", {"request": request, "active_page": "dashboard"})

@app.get("/ui/orders", response_class=HTMLResponse)
def ui_orders(request: Request):
    orders = _get_active_orders_data()
    return templates.TemplateResponse("orders.html", {"request": request, "orders": orders, "active_page": "orders"})

@app.get("/ui/reference", response_class=HTMLResponse)
def ui_reference(request: Request):
    data = _get_reference_data_internal()
    return templates.TemplateResponse("reference.html", {"request": request, "data": data, "active_page": "reference"})

@app.get("/agent", response_class=HTMLResponse)
def agent_ui(request: Request):
    return templates.TemplateResponse("agent.html", {"request": request, "active_page": "agent"})

# --- API Endpoints ---

@app.get("/health", response_class=HTMLResponse)
def health_check_ui(request: Request):
    return templates.TemplateResponse("health.html", {"request": request, "active_page": "health"})

@app.get("/api/health")
def health_check_json():
    return {"status": "ok"}

@app.post("/risk/evaluate")
def evaluate_risk(req: EvaluateRiskRequest):
    order = Order(**req.order.dict())
    carrier = CarrierPerformance(**req.carrier.dict())
    signals = ExternalSignals(**req.signals.dict())
    
    result = risk_engine.compute_risk(order, carrier, signals)
    return result

@app.post("/policy/decide")
def decide_policy(req: DecidePolicyRequestSafe):
    options_dc = [opt.to_dataclass() for opt in req.options]
    try:
        decision = policy_engine.decide(req.customer_type, options_dc, req.llm_confidence)
        return decision
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/plan/prescriptive")
def plan_prescriptive(req: PlanPrescriptiveRequest):
    ctx = PrescriptiveContext(
        order_id=req.order.order_id,
        customer_type=req.order.customer_type,
        destination=req.order.destination,
        promised_date=req.order.promised_date,
        ship_date=req.order.ship_date,
        current_carrier=req.order.current_carrier,
        value=req.order.value,
        risk_score=req.risk.get("risk_score", 0.0),
        risk_level=req.risk.get("risk_level", "LOW"),
        risk_factors=req.risk.get("factors", {}),
        carriers=req.carriers,
        warehouses=req.warehouses
    )
    
    result = llm_client.generate_options(ctx)
    return result

@app.get("/orders/active")
def get_active_orders():
    return _get_active_orders_data()

@app.get("/reference/carriers-and-warehouses")
def get_reference_data():
    return _get_reference_data_internal()

@app.post("/signals/by-destination")
def get_signals_by_destination(req: DestinationRequest):
    dest = req.destination.lower()
    if "mumbai" in dest:
        return {"weather_severity": 0.8, "traffic_severity": 0.9, "route_disruption": True}
    elif "london" in dest:
        return {"weather_severity": 0.6, "traffic_severity": 0.4, "route_disruption": False}
    else:
        return {"weather_severity": 0.1, "traffic_severity": 0.1, "route_disruption": False}

@app.post("/action/execute")
def execute_action(req: ExecuteActionRequest):
    # Mock execution
    return {
        "status": "SUCCESS",
        "updated_order": {
            "order_id": req.order_id,
            "status": "MITIGATED",
            "new_carrier": req.selected_option.carrier,
            "new_eta_days": req.selected_option.eta_days
        },
        "notifications": {
            "email_sent": True,
            "slack_alert": True
        }
    }

AUDIT_LOG = []

@app.post("/audit/log")
def log_audit(req: AuditLogRequest):
    entry = {
        "timestamp": datetime.datetime.now().isoformat(),
        "event": req.event,
        "details": req.details
    }
    AUDIT_LOG.append(entry)
    return {"status": "LOGGED", "log_id": len(AUDIT_LOG)}
