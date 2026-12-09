
from data_loader import load_data
from reconciliation import reconcile

expected, collections = load_data()

summary, mismatches = reconcile(expected, collections)

print("\nRIDER SUMMARY")
print(summary.to_string(index=False))

print("\nSHIPMENT MISMATCHES")
print(mismatches.to_string(index=False))

# Check expected anomalies in supplied data
assert "SF3003" in mismatches["Shipment"].values
assert "SF3005" in mismatches["Shipment"].values
assert "SF3009" in mismatches["Shipment"].values
assert "SF3022" in mismatches["Shipment"].values
assert "SF3023" in mismatches["Shipment"].values
assert "SF3024" in mismatches["Shipment"].values
assert "SF3999" in mismatches["Shipment"].values

# Correct shipment should not be flagged
assert "SF3000" not in mismatches["Shipment"].values

# Verify totals from the supplied data
totals = summary.set_index("Rider")

assert totals.loc["R1", "Total Expected"] == 7199
assert totals.loc["R1", "Total Collected"] == 8449

assert totals.loc["R5", "Difference"] == 0

# Zero difference must not hide shipment mismatches
assert not mismatches[mismatches["Rider"] == "R5"].empty

print("\nAll checks passed!")
