# Reporting & Analytics Service (Module F)

## Overview
Aggregates data from all other services for financial reporting and analytics. This is the most cascade-vulnerable service.

## Features
- Financial summary reports
- Transaction analytics
- User activity reports
- Compliance reporting
- Data export (Excel/CSV)

## Dependencies
- **Direct**: Wallet Service (B), Payment Service (C), KYC Service (E)
- **Indirect**: Auth Service (A) via all other services

## Cascade Vulnerability - CRITICAL

This service demonstrates **maximum cascade vulnerability**:

### Direct Dependencies:
1. **Wallet Service (B)**: 
   - Fetches wallet data and balances
   - If balance field type changes → Report aggregation breaks

2. **Payment Service (C)**:
   - Fetches transaction data
   - If payment status enum changes → Report counts break

3. **KYC Service (E)**:
   - Fetches KYC verification data
   - If verification levels change → Compliance reports break

### Indirect Dependency on Auth Service (A):
- Via Wallet Service: User field changes affect wallet reports
- Via Payment Service: User field changes affect transaction reports
- Via KYC Service: User field changes affect compliance reports

### Cascade Chain Example:

```
Auth Service (A) changes user model
    ↓
Wallet Service (B) updates user validation
    ↓
Payment Service (C) changes payment processing
    ↓
Reporting Service (F) reports break due to changed upstream data
```

## Tech Stack
- Python 3.11+
- FastAPI
- Pandas (data aggregation)
- OpenPyXL (Excel export)
- httpx (service communication)

## Installation

```bash
pip install -r requirements.txt
```

## Configuration
Update `.env`:
- AUTH_SERVICE_URL
- WALLET_SERVICE_URL
- PAYMENT_SERVICE_URL
- KYC_SERVICE_URL

## Running the Service

### Option 1: Direct Python
```bash
python main.py
```

### Option 2: Docker Compose (with all dependencies)
```bash
docker-compose up -d
```

Runs on port 8006.

## API Endpoints

### Reports
- `GET /api/reports/summary` - Financial summary
- `GET /api/reports/transactions` - Transaction report with filtering
- `GET /api/reports/user-activity` - User activity aggregation
- `GET /api/reports/financial-summary` - Comprehensive financial dashboard
- `GET /api/reports/compliance` - Compliance report
- `POST /api/reports/export` - Export report to Excel/CSV

### Health Check
- `GET /health` - Service health + ALL dependency statuses

## Critical Cascade Scenarios

### Scenario 1: Auth Service adds `account_tier` field
**Impact on Reporting**:
- Update user aggregation logic
- Add tier-based report filtering
- Modify dashboard metrics calculation

### Scenario 2: Wallet Service changes balance precision
**Impact on Reporting**:
- Update balance aggregation calculations
- Fix decimal precision in reports
- Adjust financial summary totals

### Scenario 3: Payment Service changes transaction status enum
**Impact on Reporting**:
- Update transaction status filters
- Fix status-based aggregations
- Update compliance report logic

### Scenario 4: KYC Service changes verification levels
**Impact on Reporting**:
- Update verified users count logic
- Fix risk-level calculations
- Modify compliance metrics

## Monitoring
- Health endpoint shows ALL upstream dependencies
- Track report generation times
- Monitor data aggregation failures
- Alert on ANY upstream service failure
- Validate report data consistency

## Testing

```bash
# Get financial summary
curl -X GET http://localhost:8006/api/reports/summary \
  -H "Authorization: Bearer <token>"

# Get transaction report
curl -X GET "http://localhost:8006/api/reports/transactions?start_date=2024-01-01&end_date=2024-12-31" \
  -H "Authorization: Bearer <token>"

# Get user activity
curl -X GET http://localhost:8006/api/reports/user-activity?user_id=1 \
  -H "Authorization: Bearer <token>"

# Export report
curl -X POST http://localhost:8006/api/reports/export \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{"report_type":"financial_summary","format":"xlsx"}'
```

## Key Characteristics

### Most Cascade-Vulnerable Service
- Depends on ALL other business services
- Any upstream change can break reports
- Requires comprehensive integration testing
- Needs robust error handling

### Data Consistency Challenges
- Reports may show stale data if services are slow
- Need eventual consistency handling
- Must gracefully handle partial data from some services

### Production Considerations

1. **Report Caching**: Cache aggregated reports to reduce service calls
2. **Batch Reports**: Generate reports during off-peak hours
3. **Data Validation**: Validate aggregated data before returning
4. **Circuit Breakers**: Implement for upstream service calls
5. **Fallback Logic**: Return cached or partial data if services are down

## Deployment Order

This service should be:
1. **Deployed Last** - After all other services are stable
2. **Tested Last** - Comprehensive integration testing required
3. **Updated Last** - When changes cascade from other services

## Documentation References

For understanding cascade effects, see:
- Auth Service: Core user model
- Wallet Service: Balance management
- Payment Service: Transaction processing
- KYC Service: Verification status
- Each service's README for specific API contracts
