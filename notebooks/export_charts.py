from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

sns.set_theme(style="whitegrid")

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = PROJECT_ROOT / "data" / "cleaned_customer_churn.csv"
ASSETS_DIR = PROJECT_ROOT / "assets"
ASSETS_DIR.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(DATA_PATH)
df["tenure_group"] = pd.Categorical(
    df["tenure_group"],
    categories=["0-12", "13-24", "25-48", "49-72"],
    ordered=True,
)


def plot_churn_bar(
    frame: pd.DataFrame,
    group_col: str,
    title: str,
    xlabel: str,
    out_name: str,
    sort_by_rate: bool = False,
    rotate_xticks: int = 0,
) -> None:
    """Plot a churn rate (%) bar chart with percentage labels and save to assets/."""
    tbl = (
        frame.groupby(group_col, observed=False)["Churn_Flag"]
        .mean()
        .mul(100)
        .round(2)
        .reset_index(name="Churn_Rate_Pct")
    )
    if sort_by_rate:
        tbl = tbl.sort_values("Churn_Rate_Pct", ascending=False)

    fig, ax = plt.subplots(figsize=(7, 4.2))
    sns.barplot(
        data=tbl,
        x=group_col,
        y="Churn_Rate_Pct",
        hue=group_col,
        palette="viridis",
        legend=False,
        ax=ax,
    )
    for container in ax.containers:
        ax.bar_label(container, fmt="%.2f%%", padding=3, fontsize=9)
    ax.set_ylim(0, max(tbl["Churn_Rate_Pct"].max() * 1.18, 10))
    ax.set_title(title, fontsize=12, fontweight="bold")
    ax.set_xlabel(xlabel, fontsize=10)
    ax.set_ylabel("Churn Rate (%)", fontsize=10)
    if rotate_xticks:
        ax.tick_params(axis="x", rotation=rotate_xticks)
        for label in ax.get_xticklabels():
            label.set_horizontalalignment("right")
    fig.tight_layout()
    fig.savefig(ASSETS_DIR / out_name, dpi=150)
    plt.close(fig)


# 1. Contract
plot_churn_bar(
    df,
    "Contract",
    "Churn Rate by Contract Type",
    "Contract Type",
    "01_churn_by_contract.png",
    sort_by_rate=True,
)

# 2. Tenure group
plot_churn_bar(
    df,
    "tenure_group",
    "Churn Rate by Tenure Group (Months)",
    "Tenure Group (Months)",
    "02_churn_by_tenure_group.png",
)

# 3. MonthlyCharges Churned vs Retained (box plot)
fig, ax = plt.subplots(figsize=(6.5, 4.2))
sns.boxplot(
    data=df,
    x="Churn",
    y="MonthlyCharges",
    hue="Churn",
    palette={"No": "#2a9d8f", "Yes": "#e76f51"},
    legend=False,
    ax=ax,
)
ax.set_title("Monthly Charges: Churned vs. Retained", fontsize=12, fontweight="bold")
ax.set_xlabel("Churn Status", fontsize=10)
ax.set_ylabel("Monthly Charges ($)", fontsize=10)
fig.tight_layout()
fig.savefig(ASSETS_DIR / "03_monthly_charges_churned_vs_retained.png", dpi=150)
plt.close(fig)

# 4. InternetService
plot_churn_bar(
    df,
    "InternetService",
    "Churn Rate by Internet Service",
    "Internet Service",
    "04_churn_by_internet_service.png",
    sort_by_rate=True,
)

# 5. PaymentMethod
plot_churn_bar(
    df,
    "PaymentMethod",
    "Churn Rate by Payment Method",
    "Payment Method",
    "05_churn_by_payment_method.png",
    sort_by_rate=True,
    rotate_xticks=20,
)

# 6. TechSupport & OnlineSecurity grouped
fig, axes = plt.subplots(1, 2, figsize=(11, 4.2), sharey=True)
for ax, col, title in zip(
    axes,
    ["TechSupport", "OnlineSecurity"],
    ["Churn Rate by Tech Support", "Churn Rate by Online Security"],
):
    tbl = (
        df.groupby(col, observed=False)["Churn_Flag"]
        .mean()
        .mul(100)
        .round(2)
        .reset_index(name="Churn_Rate_Pct")
        .sort_values("Churn_Rate_Pct", ascending=False)
    )
    sns.barplot(
        data=tbl,
        x=col,
        y="Churn_Rate_Pct",
        hue=col,
        palette="viridis",
        legend=False,
        ax=ax,
    )
    for container in ax.containers:
        ax.bar_label(container, fmt="%.2f%%", padding=3, fontsize=9)
    ax.set_ylim(0, 50)
    ax.set_title(title, fontsize=11, fontweight="bold")
    ax.set_xlabel(col, fontsize=10)
    ax.set_ylabel("Churn Rate (%)", fontsize=10)
fig.tight_layout()
fig.savefig(ASSETS_DIR / "06_churn_by_techsupport_onlinesecurity.png", dpi=150)
plt.close(fig)

# 7. Demographics 2x2
fig, axes = plt.subplots(2, 2, figsize=(10, 7.5), sharey=True)
demo_cols = [
    ("gender", "Churn Rate by Gender"),
    ("SeniorCitizen", "Churn Rate by Senior Citizen"),
    ("Partner", "Churn Rate by Partner"),
    ("Dependents", "Churn Rate by Dependents"),
]
for ax, (col, title) in zip(axes.flat, demo_cols):
    tbl = (
        df.groupby(col, observed=False)["Churn_Flag"]
        .mean()
        .mul(100)
        .round(2)
        .reset_index(name="Churn_Rate_Pct")
    )
    sns.barplot(
        data=tbl,
        x=col,
        y="Churn_Rate_Pct",
        hue=col,
        palette="viridis",
        legend=False,
        ax=ax,
    )
    for container in ax.containers:
        ax.bar_label(container, fmt="%.2f%%", padding=3, fontsize=9)
    ax.set_ylim(0, 50)
    ax.set_title(title, fontsize=11, fontweight="bold")
    ax.set_xlabel(col, fontsize=10)
    ax.set_ylabel("Churn Rate (%)", fontsize=10)
fig.tight_layout()
fig.savefig(ASSETS_DIR / "07_churn_by_demographics.png", dpi=150)
plt.close(fig)

# 8. Correlation heatmap
num_cols = ["tenure", "MonthlyCharges", "TotalCharges", "Churn_Flag"]
corr = df[num_cols].corr()
fig, ax = plt.subplots(figsize=(6.5, 5))
sns.heatmap(corr, annot=True, fmt=".2f", cmap="coolwarm", center=0, square=True, ax=ax)
ax.set_title("Correlation Matrix (Numeric Features)", fontsize=12, fontweight="bold")
fig.tight_layout()
fig.savefig(ASSETS_DIR / "08_correlation_heatmap.png", dpi=150)
plt.close(fig)

print("Exported 8 charts to", ASSETS_DIR)
