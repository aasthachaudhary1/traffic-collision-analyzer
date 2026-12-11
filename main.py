

import sys
from pathlib import Path

import pandas as pd
import matplotlib

matplotlib.use("Agg")  # save charts as image files, no window needed
import matplotlib.pyplot as plt

CSV_FILE = sys.argv[1] if len(sys.argv) > 1 else "Calderdale_collisions_2023.csv"
OUTPUT_DIR = Path("output")

SEVERITY_ORDER = {"Slight": 1, "Serious": 2, "Fatal": 3}   # higher = worse
WEEKDAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]


# ------------------------------------------------------------- 1. load data
def load_data(path):
    df = pd.read_csv(path)
    df.columns = df.columns.str.strip()          # remove stray spaces in names
    print(f"Loaded {len(df)} collision records from {path}\n")
    return df


# ------------------------------------------------------------- 2. clean data
def clean_data(df):
    before = len(df)
    df = df.drop_duplicates(subset="Reference Number").copy()

    # dates are dd/mm/yyyy, so dayfirst=True is important
    df["date"] = pd.to_datetime(df["Accident Date"], dayfirst=True, errors="coerce")
    df["hour"] = pd.to_datetime(df["Time (24hr)"], format="%H:%M:%S", errors="coerce").dt.hour
    df = df.dropna(subset=["date", "hour"])
    df["hour"] = df["hour"].astype(int)
    df["weekday"] = df["date"].dt.day_name()
    df["month"] = df["date"].dt.month_name()

    # each collision has up to 5 casualties (columns 'Casualty Severity 1..5')
    sev_cols = [f"Casualty Severity {i}" for i in range(1, 6)]
    sev = df[sev_cols].apply(lambda col: col.map(SEVERITY_ORDER))   # 'na'/NaN become NaN
    df["casualties"] = sev.notna().sum(axis=1)
    worst = sev.max(axis=1)
    df["worst_severity"] = worst.map({v: k for k, v in SEVERITY_ORDER.items()})

    print(f"Cleaned data: {before} rows -> {len(df)} rows\n")
    return df


# ------------------------------------------------------------- 3. analysis
def analyse(df):
    r = {
        "total": len(df),
        "first_date": df["date"].min().date(),
        "last_date": df["date"].max().date(),
        "casualties": int(df["casualties"].sum()),
        "by_hour": df["hour"].value_counts().sort_index(),
        "by_weekday": df["weekday"].value_counts().reindex(WEEKDAYS),
        "by_month": df.groupby(df["date"].dt.month).size(),
        "by_weather": df["Weather Conditions"].value_counts(),
        "by_surface": df["Road Surface"].value_counts(),
        "by_lighting": df["Lighting Conditions"].value_counts(),
        "by_road_class": df["1st Road Class"].value_counts(),
        "by_severity": df["worst_severity"].value_counts().reindex(["Slight", "Serious", "Fatal"]),
    }
    r["peak_hour"] = int(r["by_hour"].idxmax())
    r["busiest_weekday"] = r["by_weekday"].idxmax()
    r["wet_share"] = 100 * (df["Road Surface"] != "Dry").mean()
    r["dark_share"] = 100 * df["Lighting Conditions"].str.startswith("Darkness").mean()
    r["serious_fatal_share"] = 100 * df["worst_severity"].isin(["Serious", "Fatal"]).mean()
    return r


def print_summary(r):
    print("=" * 50)
    print("TRAFFIC COLLISION SUMMARY - CALDERDALE 2023")
    print("=" * 50)
    print(f"Period covered        : {r['first_date']} to {r['last_date']}")
    print(f"Total collisions      : {r['total']}")
    print(f"Total casualties      : {r['casualties']}")
    print(f"Peak hour             : {r['peak_hour']}:00 - {r['peak_hour'] + 1}:00")
    print(f"Busiest weekday       : {r['busiest_weekday']}")
    print(f"On non-dry roads      : {r['wet_share']:.1f}%")
    print(f"In darkness           : {r['dark_share']:.1f}%")
    print(f"Serious or fatal      : {r['serious_fatal_share']:.1f}%")
    print("\nCollisions by worst casualty severity:")
    print(r["by_severity"].to_string())
    print("\nCollisions by road class:")
    print(r["by_road_class"].to_string())
    print("\nTop weather conditions:")
    print(r["by_weather"].head(3).to_string())
    print("=" * 50)


# ------------------------------------------------------------- 4. charts
def save_bar(series, title, xlabel, filename, rotate=0, horizontal=False):
    fig, ax = plt.subplots(figsize=(9, 4.5))
    series.plot(kind="barh" if horizontal else "bar", ax=ax, color="#2f6fb5")
    ax.set_title(title)
    if horizontal:
        ax.set_xlabel("Number of collisions")
        ax.set_ylabel(xlabel)
    else:
        ax.set_xlabel(xlabel)
        ax.set_ylabel("Number of collisions")
        plt.xticks(rotation=rotate)
    plt.tight_layout()
    fig.savefig(OUTPUT_DIR / filename, dpi=120)
    plt.close(fig)


def make_charts(r):
    OUTPUT_DIR.mkdir(exist_ok=True)
    save_bar(r["by_hour"], "Collisions by hour of day", "Hour (24h)", "by_hour.png")
    save_bar(r["by_weekday"], "Collisions by weekday", "Weekday", "by_weekday.png", rotate=30)
    save_bar(r["by_weather"], "Collisions by weather", "Weather", "by_weather.png", horizontal=True)
    save_bar(r["by_surface"], "Collisions by road surface", "Road surface", "by_surface.png", horizontal=True)
    save_bar(r["by_road_class"], "Collisions by road class", "Road class", "by_road_class.png")
    save_bar(r["by_severity"], "Collisions by worst casualty severity", "Severity", "by_severity.png")
    print(f"Charts saved in the '{OUTPUT_DIR}' folder.")


# ------------------------------------------------------------- main
def main():
    df = clean_data(load_data(CSV_FILE))
    results = analyse(df)
    print_summary(results)
    make_charts(results)


if __name__ == "__main__":
    main()