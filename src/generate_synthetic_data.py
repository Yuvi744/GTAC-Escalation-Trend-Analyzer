import random
from pathlib import Path
from datetime import datetime, timedelta

import pandas as pd


OUTPUT_PATH = Path("data/synthetic_gtac_escalation_data.csv")
OUTPUT_PATH.parent.mkdir(exist_ok=True)

random.seed(42)

NUM_ROWS = 4000

MODULE_GROUPS = ["APIM", "TCU", "ECG", "IPMA", "CNVS", "IPC", "FSA"]

ISSUE_CATEGORIES = {
    "APIM": ["Software", "Programming", "Bluetooth", "CarPlay", "Android Auto", "Screen Freeze"],
    "TCU": ["Connectivity", "Modem", "OTA", "Signal Loss", "Connected Services"],
    "ECG": ["Network", "Gateway", "CAN Communication", "Module Communication", "Ethernet"],
    "IPMA": ["Camera", "Calibration", "Lane Assist", "ADAS Warning", "Image Processing"],
    "CNVS": ["Camera", "360 View", "Parking Aid", "Video Feed", "Image Quality"],
    "IPC": ["Display", "Cluster Warning", "Gauge Concern", "Software", "Message Center"],
    "FSA": ["Campaign", "Recall", "Repair Validation", "Dealer Process", "Part Availability"],
}

GTAC_REASONS = [
    "Unable to isolate root cause at L1",
    "Software concern requires engineering review",
    "Repeat concern on same VIN",
    "Diagnostic ambiguity",
    "Calibration failure needs L2 review",
    "Connected services concern",
    "Programming failure after standard procedure",
    "Module communication concern",
    "Dealer repair direction needed",
    "Potential product concern pattern",
    "Unexpected DTC behavior",
    "Field concern requires deeper analysis",
]

PRIORITIES = ["Low", "Medium", "High", "Critical"]
REGIONS = ["East", "Central", "West", "Mountain", "South"]
ANALYSTS = [f"Analyst_{chr(65 + i)}" for i in range(15)]
STATUSES = ["Closed", "Open", "Pending Engineering", "Returned to L1"]

START_DATE = datetime(2025, 10, 1)
END_DATE = datetime(2026, 1, 31)


def random_date(start_date, end_date):
    """Return a random date between start_date and end_date."""
    delta_days = (end_date - start_date).days
    return start_date + timedelta(days=random.randint(0, delta_days))


def weighted_module():
    """
    Create realistic module distribution.
    APIM and TCU have higher volume.
    """
    modules = ["APIM", "TCU", "ECG", "IPMA", "CNVS", "IPC", "FSA"]
    weights = [0.28, 0.20, 0.14, 0.13, 0.10, 0.10, 0.05]
    return random.choices(modules, weights=weights, k=1)[0]


def escalation_probability(module_group, priority):
    """
    Create different escalation rates by module and priority.
    """
    base_rates = {
        "APIM": 0.18,
        "TCU": 0.22,
        "ECG": 0.16,
        "IPMA": 0.20,
        "CNVS": 0.12,
        "IPC": 0.10,
        "FSA": 0.08,
    }

    priority_boost = {
        "Low": -0.04,
        "Medium": 0.00,
        "High": 0.08,
        "Critical": 0.16,
    }

    probability = base_rates[module_group] + priority_boost[priority]
    return min(max(probability, 0.02), 0.60)


def generate_vin_pool():
    """
    Create a pool of fake VIN IDs.
    Some VINs will repeat to simulate repeat vehicle concerns.
    """
    return [f"VIN_{str(i).zfill(6)}" for i in range(1, 2301)]


def choose_vin(vin_pool):
    """
    Weight a subset of VINs to appear more often.
    This creates repeat VIN patterns.
    """
    if random.random() < 0.22:
        repeat_vins = vin_pool[:250]
        return random.choice(repeat_vins)
    return random.choice(vin_pool)


def generate_dataset(num_rows):
    rows = []
    vin_pool = generate_vin_pool()

    for i in range(1, num_rows + 1):
        contact_id = f"CASE_{100000 + i}"
        vin = choose_vin(vin_pool)

        module_group = weighted_module()
        issue_category = random.choice(ISSUE_CATEGORIES[module_group])
        priority = random.choices(
            PRIORITIES,
            weights=[0.15, 0.45, 0.30, 0.10],
            k=1
        )[0]

        created_date = random_date(START_DATE, END_DATE)

        escalated = random.random() < escalation_probability(module_group, priority)

        if escalated:
            days_to_escalate = random.randint(1, 8)
            gtac_escalation_date = created_date + timedelta(days=days_to_escalate)
            gtac_reason = random.choice(GTAC_REASONS)
        else:
            days_to_escalate = ""
            gtac_escalation_date = ""
            gtac_reason = "Not Escalated"

        case_age_days = random.randint(1, 30)

        if escalated:
            status = random.choices(
                STATUSES,
                weights=[0.62, 0.14, 0.18, 0.06],
                k=1
            )[0]
        else:
            status = random.choices(
                ["Closed", "Open"],
                weights=[0.86, 0.14],
                k=1
            )[0]

        if status == "Closed":
            closed_date = created_date + timedelta(days=random.randint(1, 14))
        else:
            closed_date = ""

        analyst = random.choice(ANALYSTS)
        region = random.choice(REGIONS)

        rows.append({
            "contact_id": contact_id,
            "vin": vin,
            "created_date": created_date.strftime("%Y-%m-%d"),
            "closed_date": closed_date.strftime("%Y-%m-%d") if closed_date else "",
            "module_group": module_group,
            "issue_category": issue_category,
            "priority": priority,
            "analyst": analyst,
            "escalated_to_gtac": "Yes" if escalated else "No",
            "gtac_escalation_date": (
                gtac_escalation_date.strftime("%Y-%m-%d")
                if escalated else ""
            ),
            "gtac_reason": gtac_reason,
            "days_to_escalate": days_to_escalate,
            "case_age_days": case_age_days,
            "status": status,
            "region": region,
        })

    return pd.DataFrame(rows)


def main():
    df = generate_dataset(NUM_ROWS)
    df.to_csv(OUTPUT_PATH, index=False)

    print(f"Generated {len(df)} synthetic records.")
    print(f"Saved file to: {OUTPUT_PATH}")
    print("\nPreview:")
    print(df.head())


if __name__ == "__main__":
    main()