import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path


DATA_PATH = Path("data/synthetic_gtac_escalation_data.csv")
OUTPUT_DIR = Path("outputs")
CHART_DIR = OUTPUT_DIR / "charts"

OUTPUT_DIR.mkdir(exist_ok=True)
CHART_DIR.mkdir(exist_ok=True)


def load_data(file_path):
    df = pd.read_csv(file_path)

    df["created_date"] = pd.to_datetime(df["created_date"], errors="coerce")
    df["closed_date"] = pd.to_datetime(df["closed_date"], errors="coerce")
    df["gtac_escalation_date"] = pd.to_datetime(df["gtac_escalation_date"], errors="coerce")

    df["module_group"] = df["module_group"].str.upper().str.strip()
    df["escalated_to_gtac"] = df["escalated_to_gtac"].str.upper().str.strip()
    df["priority"] = df["priority"].str.title().str.strip()
    df["status"] = df["status"].str.title().str.strip()

    return df


def create_summary_tables(df):
    gtac_df = df[df["escalated_to_gtac"] == "YES"].copy()

    gtac_df["escalation_week"] = (
        gtac_df["gtac_escalation_date"]
        .dt.to_period("W")
        .astype(str)
    )

    total_cases = (
        df.groupby("module_group")
        .agg(total_contacts=("contact_id", "nunique"))
        .reset_index()
    )

    gtac_summary = (
        gtac_df.groupby("module_group")
        .agg(
            gtac_escalations=("contact_id", "nunique"),
            unique_vins=("vin", "nunique"),
            avg_days_to_escalate=("days_to_escalate", "mean"),
            avg_case_age_days=("case_age_days", "mean")
        )
        .reset_index()
    )

    module_summary = total_cases.merge(
        gtac_summary,
        on="module_group",
        how="left"
    )

    module_summary["gtac_escalations"] = module_summary["gtac_escalations"].fillna(0)
    module_summary["unique_vins"] = module_summary["unique_vins"].fillna(0)

    module_summary["escalation_rate_percent"] = (
        module_summary["gtac_escalations"] /
        module_summary["total_contacts"] * 100
    ).round(2)

    module_summary = module_summary.sort_values(
        by="gtac_escalations",
        ascending=False
    )

    weekly_trend = (
        gtac_df.groupby(["escalation_week", "module_group"])
        .agg(gtac_escalations=("contact_id", "nunique"))
        .reset_index()
    )

    top_reasons = (
        gtac_df.groupby(["module_group", "gtac_reason"])
        .agg(count=("contact_id", "nunique"))
        .reset_index()
        .sort_values(by="count", ascending=False)
    )

    repeat_vins = (
        df.groupby("vin")
        .agg(
            total_contacts=("contact_id", "nunique"),
            gtac_escalations=("escalated_to_gtac", lambda x: (x == "YES").sum())
        )
        .reset_index()
    )

    repeat_vins = repeat_vins[
        repeat_vins["total_contacts"] > 1
    ].sort_values(by="total_contacts", ascending=False)

    open_aged_gtac = gtac_df[
        gtac_df["status"] != "Closed"
    ].sort_values(by="case_age_days", ascending=False)

    return {
        "module_summary": module_summary,
        "weekly_trend": weekly_trend,
        "top_reasons": top_reasons,
        "repeat_vins": repeat_vins,
        "open_aged_gtac": open_aged_gtac
    }


def export_to_excel(summary_tables):
    output_file = OUTPUT_DIR / "gtac_escalation_summary.xlsx"

    with pd.ExcelWriter(output_file, engine="openpyxl") as writer:
        for sheet_name, table in summary_tables.items():
            table.to_excel(writer, sheet_name=sheet_name[:31], index=False)

    print(f"Excel report created: {output_file}")


def create_charts(summary_tables):
    module_summary = summary_tables["module_summary"]
    weekly_trend = summary_tables["weekly_trend"]

    sns.set_theme(style="whitegrid")

    plt.figure(figsize=(10, 6))
    sns.barplot(
        data=module_summary,
        x="module_group",
        y="gtac_escalations"
    )
    plt.title("GTAC Escalations by Module Group")
    plt.xlabel("Module Group")
    plt.ylabel("GTAC Escalations")
    plt.tight_layout()
    plt.savefig(CHART_DIR / "gtac_escalations_by_module.png")
    plt.close()

    plt.figure(figsize=(10, 6))
    sns.barplot(
        data=module_summary.sort_values(
            by="escalation_rate_percent",
            ascending=False
        ),
        x="module_group",
        y="escalation_rate_percent"
    )
    plt.title("GTAC Escalation Rate by Module Group")
    plt.xlabel("Module Group")
    plt.ylabel("Escalation Rate (%)")
    plt.tight_layout()
    plt.savefig(CHART_DIR / "escalation_rate_by_module.png")
    plt.close()

    if not weekly_trend.empty:
        pivot_trend = weekly_trend.pivot(
            index="escalation_week",
            columns="module_group",
            values="gtac_escalations"
        ).fillna(0)

        plt.figure(figsize=(12, 7))
        for module in pivot_trend.columns:
            plt.plot(
                pivot_trend.index,
                pivot_trend[module],
                marker="o",
                label=module
            )

        plt.title("Weekly GTAC Escalation Trend by Module Group")
        plt.xlabel("Escalation Week")
        plt.ylabel("GTAC Escalations")
        plt.xticks(rotation=45)
        plt.legend()
        plt.tight_layout()
        plt.savefig(CHART_DIR / "weekly_gtac_trend.png")
        plt.close()

    print(f"Charts saved in: {CHART_DIR}")


def print_executive_summary(summary_tables):
    module_summary = summary_tables["module_summary"]

    top_volume_module = module_summary.iloc[0]

    top_rate_module = module_summary.sort_values(
        by="escalation_rate_percent",
        ascending=False
    ).iloc[0]

    print("\nExecutive Summary")
    print("-----------------")
    print(
        f"{top_volume_module['module_group']} had the highest GTAC escalation volume "
        f"with {int(top_volume_module['gtac_escalations'])} escalations."
    )
    print(
        f"{top_rate_module['module_group']} had the highest GTAC escalation rate at "
        f"{top_rate_module['escalation_rate_percent']}%."
    )
    print(
        "Recommended action: review L1 documentation, coaching gaps, and L2/L3 escalation quality "
        "for high-volume and high-rate modules."
    )


def main():
    df = load_data(DATA_PATH)

    summary_tables = create_summary_tables(df)

    export_to_excel(summary_tables)
    create_charts(summary_tables)
    print_executive_summary(summary_tables)


if __name__ == "__main__":
    main()