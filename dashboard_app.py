import pandas as pd
import streamlit as st
from pathlib import Path

DATA_FILE = Path(__file__).parent / "Cleaned_Marketing_Campaign_Data.xlsx"

@st.cache_data
def load_data():
    df = pd.read_excel(DATA_FILE, sheet_name="Cleaned_Data")
    df["conversion"] = df["y"].map({"yes": 1, "no": 0})
    return df


def format_percent(value):
    return f"{value:.1%}" if pd.notna(value) else "N/A"


def main():
    st.set_page_config(
        page_title="Marketing Funnel Dashboard",
        page_icon="📊",
        layout="centered",
    )

    st.markdown(
        "<style>div.block-container{max-width:900px; padding:1rem 1rem 1rem 1rem;}</style>",
        unsafe_allow_html=True,
    )

    st.title("Marketing Funnel & Conversion Dashboard")
    st.markdown(
        "Use the filters on the left to explore campaign performance, customer segments, and conversion behavior."
    )

    df = load_data()

    with st.sidebar:
        st.header("Filters")
        age_range = st.slider(
            "Age Range",
            int(df["age"].min()),
            int(df["age"].max()),
            (int(df["age"].min()), int(df["age"].quantile(0.95))),
        )

        jobs = st.multiselect(
            "Job",
            options=sorted(df["job"].dropna().unique()),
            default=sorted(df["job"].unique()),
        )

        educations = st.multiselect(
            "Education",
            options=sorted(df["education"].dropna().unique()),
            default=sorted(df["education"].unique()),
        )

        contacts = st.multiselect(
            "Contact Method",
            options=sorted(df["contact"].dropna().unique()),
            default=sorted(df["contact"].unique()),
        )

        months = st.multiselect(
            "Month",
            options=sorted(df["month"].dropna().unique()),
            default=sorted(df["month"].unique()),
        )

        housing = st.multiselect(
            "Housing Loan",
            options=sorted(df["housing"].dropna().unique()),
            default=sorted(df["housing"].unique()),
        )

        loan = st.multiselect(
            "Personal Loan",
            options=sorted(df["loan"].dropna().unique()),
            default=sorted(df["loan"].unique()),
        )

        st.markdown("---")
        st.write("Data rows: ", len(df))

    filtered = df[
        (df["age"] >= age_range[0])
        & (df["age"] <= age_range[1])
        & df["job"].isin(jobs)
        & df["education"].isin(educations)
        & df["contact"].isin(contacts)
        & df["month"].isin(months)
        & df["housing"].isin(housing)
        & df["loan"].isin(loan)
    ]

    total_records = len(filtered)
    converted = filtered["conversion"].sum()
    conversion_rate = converted / total_records if total_records else 0

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Records", total_records)
    col2.metric("Converted", int(converted))
    col3.metric("Conversion Rate", format_percent(conversion_rate))
    col4.metric("Avg Balance", f"${filtered['balance'].mean():,.0f}")

    st.markdown("### Conversion Overview")
    if total_records == 0:
        st.warning("No rows match the current filter selection.")
        return

    summary = (
        filtered.groupby(["y"])
        .size()
        .reset_index(name="count")
        .sort_values(by="count", ascending=False)
    )
    st.bar_chart(summary.set_index("y")["count"])

    st.markdown("### Key Conversion Drivers")
    metric_cols = ["job", "education", "contact", "month"]

    for i, col in enumerate(metric_cols):
        if i % 2 == 0:
            row = st.columns(2)
        conversion_by_col = (
            filtered.groupby(col)["conversion"]
            .mean()
            .reset_index(name="conversion_rate")
            .sort_values("conversion_rate", ascending=False)
        )
        row[i % 2].write(f"**Conversion Rate by {col.title()}**")
        row[i % 2].bar_chart(
            conversion_by_col.set_index(col)["conversion_rate"].apply(lambda x: x * 100)
        )

    st.markdown("### Distribution Charts")
    dist_col1, dist_col2 = st.columns(2)
    dist_col1.write("**Age Distribution**")
    dist_col1.bar_chart(filtered["age"].value_counts().sort_index())
    dist_col2.write("**Balance Distribution**")
    dist_col2.line_chart(filtered["balance"].rolling(window=20).mean())

    st.markdown("### Selected Data")
    st.dataframe(filtered.reset_index(drop=True))

    st.markdown(
        "---"
        "\nThis dashboard is based on the cleaned marketing campaign data from `Cleaned_Marketing_Campaign_Data.xlsx`. Use the filters to identify the most promising customer segments and campaign conditions for conversion."
    )


if __name__ == "__main__":
    main()
