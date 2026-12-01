#!/usr/bin/env python3
"""
MSME AI Cash-Flow Optimizer - Starter Demo
==========================================
A practical pure-Python tool for Indian MSMEs to forecast cash flow,
age receivables, and generate actionable recommendations.

No external dependencies required.
Sample data is included for immediate demonstration.

Author: ShihaiSuru
Date: 2026-12-01
"""

from datetime import datetime, timedelta
from collections import defaultdict
from typing import List, Dict

# ---------------------------------------------------------------------------
# Sample Data (realistic Indian MSME context)
# ---------------------------------------------------------------------------

SAMPLE_INVOICES = [
    {"id": "INV-2026-001", "customer": "Reliance Retail", "amount": 250000, "due_date": "2026-11-15", "status": "overdue", "gstin": "27AABCR1234A1Z5"},
    {"id": "INV-2026-002", "customer": "Tata Motors Supplier", "amount": 180000, "due_date": "2026-12-10", "status": "pending", "gstin": "27AABCT5678B1Z9"},
    {"id": "INV-2026-003", "customer": "Local Distributor", "amount": 75000, "due_date": "2026-11-28", "status": "overdue", "gstin": "07AABCD9012C1Z3"},
    {"id": "INV-2026-004", "customer": "BigBasket", "amount": 320000, "due_date": "2026-12-20", "status": "pending", "gstin": "29AABCB3456D1Z7"},
    {"id": "INV-2026-005", "customer": "Small Retailer", "amount": 45000, "due_date": "2026-10-30", "status": "overdue", "gstin": "09AABCS7890E1Z1"},
]

SAMPLE_UPI_TRANSACTIONS = [
    {"date": "2026-11-25", "type": "in", "amount": 85000, "ref": "UPI/RELIANCE/123456", "description": "Partial payment INV-2026-001"},
    {"date": "2026-11-28", "type": "out", "amount": 42000, "ref": "UPI/VENDOR/789012", "description": "Raw material payment"},
    {"date": "2026-12-01", "type": "in", "amount": 120000, "ref": "UPI/TATA/345678", "description": "Advance against INV-2026-002"},
]

SAMPLE_GST_CREDITS = [
    {"period": "Nov-2026", "itc_available": 18500, "status": "claimable"},
    {"period": "Oct-2026", "itc_available": 9200, "status": "claimed"},
]

CURRENT_BANK_BALANCE = 145000  # INR

# ---------------------------------------------------------------------------
# Core Logic
# ---------------------------------------------------------------------------

def parse_date(date_str: str) -> datetime:
    """Parse YYYY-MM-DD string into datetime."""
    return datetime.strptime(date_str, "%Y-%m-%d")

def calculate_aging(invoices: List[Dict], today: datetime) -> Dict:
    """Bucket overdue and upcoming invoices by age."""
    aging = {
        "0-30": [],
        "31-60": [],
        "61-90": [],
        "90+": [],
        "upcoming": []
    }
    for inv in invoices:
        due = parse_date(inv["due_date"])
        days = (today - due).days
        if days < 0:
            aging["upcoming"].append(inv)
        elif days <= 30:
            aging["0-30"].append(inv)
        elif days <= 60:
            aging["31-60"].append(inv)
        elif days <= 90:
            aging["61-90"].append(inv)
        else:
            aging["90+"].append(inv)
    return aging

def forecast_cashflow(balance: float, invoices: List[Dict], upi: List[Dict], today: datetime, days: int = 30) -> float:
    """Simple forecast: current balance + expected inflows - expected outflows."""
    projected = balance
    horizon = today + timedelta(days=days)

    # Assume pending invoices due within horizon will be collected (optimistic)
    for inv in invoices:
        if inv["status"] == "pending":
            due = parse_date(inv["due_date"])
            if today <= due <= horizon:
                projected += inv["amount"]

    # Subtract known outgoing UPI in the period (simplified)
    for txn in upi:
        txn_date = parse_date(txn["date"])
        if txn["type"] == "out" and today <= txn_date <= horizon:
            projected -= txn["amount"]

    return projected

def generate_recommendations(aging: Dict, forecast: float, balance: float) -> List[str]:
    """Generate practical next actions for the MSME founder."""
    recs = []

    total_overdue = sum(inv["amount"] for bucket in ["0-30", "31-60", "61-90", "90+"] for inv in aging[bucket])

    if total_overdue > 100000:
        recs.append(f"🚨 High overdue receivables: ₹{total_overdue:,.0f}. Prioritize collections for 90+ day invoices via WhatsApp/email reminders.")

    if forecast < balance * 0.7:
        recs.append("⚠️ Projected cash position is declining. Consider offering 2% early-payment discount on invoices due within 15 days.")

    # TReDS suggestion (simplified eligibility)
    large_pending = [inv for inv in aging["upcoming"] if inv["amount"] > 100000]
    if large_pending:
        recs.append(f"💰 {len(large_pending)} invoice(s) over ₹1L may be eligible for TReDS discounting. Check buyer registration.")

    recs.append("✅ Claim available GST ITC promptly to improve cash position (₹18,500 claimable this period).")
    recs.append("📊 Maintain a rolling 30-day cash-flow forecast updated weekly from bank + UPI statements.")

    return recs

def main():
    today = datetime(2026, 12, 1)  # Fixed for reproducible demo
    print("=" * 60)
    print("MSME AI Cash-Flow Optimizer - Demo Run")
    print(f"Date: {today.strftime('%d %B %Y')}")
    print("=" * 60)

    print(f"\nCurrent Bank Balance: ₹{CURRENT_BANK_BALANCE:,.0f}")

    aging = calculate_aging(SAMPLE_INVOICES, today)
    print("\n📈 Receivables Aging:")
    for bucket, items in aging.items():
        total = sum(i["amount"] for i in items)
        if items:
            print(f"  {bucket:>10}: ₹{total:>10,.0f} ({len(items)} invoices)")

    forecast_30 = forecast_cashflow(CURRENT_BANK_BALANCE, SAMPLE_INVOICES, SAMPLE_UPI_TRANSACTIONS, today, 30)
    print(f"\n🔮 30-Day Cash-Flow Forecast: ₹{forecast_30:,.0f}")

    print("\n💡 Recommended Actions:")
    for rec in generate_recommendations(aging, forecast_30, CURRENT_BANK_BALANCE):
        print(f"  • {rec}")

    print("\n" + "=" * 60)
    print("Demo complete. Replace sample data with your real invoices/UPI/GST for live use.")
    print("Next: add an LLM layer for natural-language insights and collection drafting.")

if __name__ == "__main__":
    main()
