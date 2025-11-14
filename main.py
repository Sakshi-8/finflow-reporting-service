"""
Reporting & Analytics Service (Module F)
Aggregates data from all services for analytics and reporting.
Most vulnerable to cascades!
"""
from fastapi import FastAPI, HTTPException, Depends, Header
from fastapi.middleware.cors import CORSMiddleware
from datetime import datetime
import uvicorn
import os
from dotenv import load_dotenv
import httpx
import logging

load_dotenv()

SERVICE_PORT = int(os.getenv("SERVICE_PORT", 8006))
AUTH_SERVICE_URL = os.getenv("AUTH_SERVICE_URL", "http://localhost:8001")
WALLET_SERVICE_URL = os.getenv("WALLET_SERVICE_URL", "http://localhost:8002")
PAYMENT_SERVICE_URL = os.getenv("PAYMENT_SERVICE_URL", "http://localhost:8003")
KYC_SERVICE_URL = os.getenv("KYC_SERVICE_URL", "http://localhost:8005")

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Reporting & Analytics Service",
    description="Aggregates from all other services (most cascade-vulnerable)",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

async def verify_token(authorization: str = Header(...)):
    """Verify token from Auth Service"""
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{AUTH_SERVICE_URL}/api/auth/verify-token",
                headers={"Authorization": authorization},
                timeout=5.0
            )
            if response.status_code == 200:
                return response.json()
    except Exception as e:
        logger.error(f"Auth error: {e}")
    raise HTTPException(status_code=401, detail="Invalid or expired token")

@app.get("/", tags=["Info"])
async def root():
    return {
        "service": "Reporting Service (Module F)",
        "version": "1.0.0",
        "direct_dependencies": ["Wallet (B)", "Payment (C)", "KYC (E)"],
        "indirect_dependencies": ["Auth (A) via Wallet"],
        "vulnerability": "CRITICAL - Affected by changes in ALL services"
    }

@app.get("/api/reports/summary", tags=["Reports"])
async def get_summary(user_data: dict = Depends(verify_token)):
    """
    Get financial summary report
    CRITICAL CASCADE: Aggregates from ALL services
    """
    now = datetime.utcnow().isoformat()
    return {
        "report_type": "financial_summary",
        "total_wallets": "(aggregate from Wallet Service)",
        "total_payments": "(aggregate from Payment Service)",
        "verified_users": "(aggregate from KYC Service/Auth)",
        "timestamp": now,
        "cascade_note": "This report depends on Wallet, Payment, and KYC services. Changes to ANY service affect this report."
    }

@app.get("/api/reports/transactions", tags=["Reports"])
async def get_transaction_report(
    start_date: str = None,
    end_date: str = None,
    user_data: dict = Depends(verify_token)
):
    """
    Transaction report with date filtering
    DEPENDENCY: Fetches data from Payment Service
    INDIRECT: Cascaded from Wallet Service schema changes
    """
    return {
        "report_type": "transactions",
        "period": {"start": start_date, "end": end_date},
        "total_transactions": 0,
        "total_volume": 0.0,
        "by_status": {},
        "by_type": {},
        "cascade_note": "If Payment Service changes transaction status enums, this breaks"
    }

@app.get("/api/reports/user-activity", tags=["Reports"])
async def get_user_activity(
    user_id: int = None,
    user_data: dict = Depends(verify_token)
):
    """
    User activity report aggregating from multiple services
    CASCADED from: Auth (user data), Wallet (balances), Payment (transactions), KYC (status)
    """
    target_user = user_id or user_data.get('user_id')
    
    activity_data = {
        "user_info": None,
        "wallets": None,
        "payments": None,
        "kyc_status": None
    }
    
    # Fetch from Auth Service
    try:
        async with httpx.AsyncClient() as client:
            user_response = await client.get(
                f"{AUTH_SERVICE_URL}/api/auth/user/{target_user}",
                timeout=5.0
            )
            if user_response.status_code == 200:
                activity_data["user_info"] = user_response.json()
    except:
        pass
    
    # Fetch from Wallet Service
    try:
        async with httpx.AsyncClient() as client:
            wallet_response = await client.get(
                f"{WALLET_SERVICE_URL}/api/wallet/user/{target_user}",
                timeout=5.0
            )
            if wallet_response.status_code == 200:
                activity_data["wallets"] = wallet_response.json()
    except:
        pass
    
    # Fetch from KYC Service
    try:
        async with httpx.AsyncClient() as client:
            kyc_response = await client.get(
                f"{KYC_SERVICE_URL}/api/kyc/status/{target_user}",
                timeout=5.0
            )
            if kyc_response.status_code == 200:
                activity_data["kyc_status"] = kyc_response.json()
    except:
        pass
    
    return {
        "report_type": "user_activity",
        "user_id": target_user,
        "data": activity_data,
        "dependencies_checked": ["Auth Service", "Wallet Service", "KYC Service"],
        "cascade_note": "Any field changes in upstream services require report schema updates"
    }

@app.get("/api/reports/financial-summary", tags=["Reports"])
async def get_financial_summary(user_data: dict = Depends(verify_token)):
    """
    Financial summary dashboard
    MOST COMPLEX CASCADE: Depends on Auth, Wallet, Payment, KYC
    """
    summary = {
        "total_users": 0,
        "verified_users": 0,
        "total_wallets": 0,
        "total_balance": 0.0,
        "total_transactions": 0,
        "transaction_volume": 0.0,
        "generated_at": datetime.utcnow().isoformat()
    }
    
    # In production: Aggregate from all services
    # CASCADE IMPACT EXAMPLE:
    # 1. Auth adds new user field → Update user count logic
    # 2. Wallet changes balance type → Update aggregation
    # 3. Payment adds new status → Update transaction counts
    # 4. KYC changes verification levels → Update verified_users logic
    
    return {
        "report_type": "financial_summary",
        "data": summary,
        "cascade_dependencies": {
            "direct": ["Wallet Service (B)", "Payment Service (C)", "KYC Service (E)"],
            "indirect": ["Auth Service (A) via Wallet, Payment, KYC"],
            "impact_note": "This report is affected by changes in ANY upstream service"
        }
    }

@app.get("/api/reports/compliance", tags=["Reports"])
async def get_compliance_report(user_data: dict = Depends(verify_token)):
    """Compliance report for regulatory requirements"""
    return {
        "report_type": "compliance",
        "kyc_completion_rate": "85%",
        "high_risk_users": 12,
        "suspicious_transactions": 3,
        "generated_at": datetime.utcnow().isoformat(),
        "cascade_note": "Depends on KYC Service data and Auth Service user fields"
    }

@app.post("/api/reports/export", tags=["Reports"])
async def export_report(
    report_type: str,
    format: str = "xlsx",
    user_data: dict = Depends(verify_token)
):
    """Export report to Excel/CSV"""
    return {
        "message": "Report export initiated",
        "report_id": "RPT-" + datetime.utcnow().strftime("%Y%m%d%H%M%S"),
        "format": format,
        "estimated_time": "2 minutes"
    }

@app.get("/health", tags=["Health"])
async def health_check():
    """
    Health check with ALL dependencies
    CRITICAL: This service depends on ALL other services
    """
    services_status = {}
    services = [
        ("auth-service", AUTH_SERVICE_URL),
        ("wallet-service", WALLET_SERVICE_URL),
        ("payment-service", PAYMENT_SERVICE_URL),
        ("kyc-aml-service", KYC_SERVICE_URL),
    ]
    
    for name, url in services:
        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(f"{url}/health", timeout=2.0)
                services_status[name] = "healthy" if response.status_code == 200 else "unhealthy"
        except:
            services_status[name] = "unhealthy"
    
    all_healthy = all(v == "healthy" for v in services_status.values())
    
    return {
        "status": "healthy" if all_healthy else "degraded",
        "service": "reporting-analytics-service",
        "module": "F",
        "version": "1.0.0",
        "dependencies": services_status,
        "cascade_vulnerability": {
            "level": "CRITICAL",
            "reason": "Depends on ALL other services for data aggregation",
            "impact": "Any upstream service change affects report accuracy"
        },
        "timestamp": datetime.utcnow().isoformat()
    }

if __name__ == "__main__":
    logger.info(f"Starting Reporting Service on port {SERVICE_PORT}...")
    uvicorn.run(app, host="0.0.0.0", port=SERVICE_PORT)
