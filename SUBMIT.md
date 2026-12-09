# How to run

Install the required dependencies using `python -m pip install -r requirements.txt`.

Run the application using:

`python -m streamlit run app.py`

Open http://localhost:8501 in your browser.

# Assumptions I made

- Both CASH and UPI payments are considered valid COD collections.
- Exact duplicate collection records are counted only once and flagged in the mismatch report.
- Multiple collection records with different timestamps are summed and flagged for review.
- Negative amounts, invalid amounts and unsupported payment modes are excluded from collection totals and flagged.
- Collections are attributed to the rider who recorded them, even if the shipment belongs to another rider.
- Unknown shipments are flagged, but their valid collections are included in the recorded rider's total.
- Shipments with zero expected COD do not require collection.
- Amounts containing commas are converted into numeric values before calculation.
- Difference is calculated as total collected minus total expected.
- Both CSV files belong to the same reconciliation period.

# One thing the AI got wrong and how I caught it

The initial AI-generated report contained incorrect overall reconciliation totals. I identified the discrepancy by independently calculating rider-wise totals and comparing them with the reported values. I used automated assertions to validate the reconciliation results instead of relying solely on AI-generated output.

# One bug I hit and how I fixed it

The collection data contained an amount formatted as `1,250`, which could not be directly converted into a numeric value. I handled this by removing commas before numeric conversion and validating the resulting values. This ensured that formatted amounts were correctly included in the reconciliation calculations.

# What I would do with more time

- Add more automated tests for edge cases and malformed input data.
- Introduce date-based reconciliation for multiple days.
- Add configurable rules for refunds and negative transactions.
- Use unique transaction IDs for more reliable duplicate detection.
- Implement a finance review workflow to resolve flagged shipments.
- Improve scalability for larger datasets.