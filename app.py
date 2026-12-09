
import streamlit as st
from data_loader import load_data
from reconciliation import reconcile

st.set_page_config(
    page_title="COD Reconciliation",
    layout="wide"
)

st.title("Rider COD Cash Reconciliation")

st.caption(
    "Compare expected COD amounts with recorded "
    "cash and UPI collections."
)

try:
    expected, collections = load_data()
    summary, mismatches = reconcile(expected, collections)

except Exception as error:
    st.error(f"Unable to generate report: {error}")
    st.stop()

# Overall summary
col1, col2, col3, col4 = st.columns(4)

total_expected = summary["Total Expected"].sum()
total_collected = summary["Total Collected"].sum()
difference = total_collected - total_expected

col1.metric("Total Expected", f"₹{total_expected:,.2f}")
col2.metric("Total Collected", f"₹{total_collected:,.2f}")
col3.metric("Net Difference", f"₹{difference:,.2f}")
col4.metric(
    "Flagged Shipments",
    mismatches["Shipment"].nunique()
)

st.caption(
    "Difference = Total Collected - Total Expected. "
    "Exact duplicates and invalid payments are excluded."
)

# Rider filter
riders = ["All Riders"] + sorted(
    summary["Rider"].tolist()
)

selected_rider = st.selectbox(
    "Select Rider",
    riders
)

if selected_rider == "All Riders":
    filtered_summary = summary
    filtered_issues = mismatches
else:
    filtered_summary = summary[
        summary["Rider"] == selected_rider
    ]

    filtered_issues = mismatches[
        mismatches["Rider"] == selected_rider
    ]

# Rider summary
st.subheader("Rider-wise Reconciliation")

st.dataframe(
    filtered_summary,
    hide_index=True,
    use_container_width=True
)

# Shipment mismatch report
st.subheader("Shipment Mismatch Report")

if filtered_issues.empty:
    st.success("No mismatches found.")
else:
    st.warning(
        f"{len(filtered_issues)} issue records found."
    )

    st.dataframe(
        filtered_issues,
        hide_index=True,
        use_container_width=True
    )

st.caption(
    "A zero rider-level difference does not necessarily "
    "mean all individual shipments match."
)

# Download reports
st.download_button(
    "Download Rider Summary",
    filtered_summary.to_csv(index=False),
    file_name="rider_summary.csv",
    mime="text/csv"
)

st.download_button(
    "Download Mismatch Report",
    filtered_issues.to_csv(index=False),
    file_name="shipment_mismatches.csv",
    mime="text/csv"
)
