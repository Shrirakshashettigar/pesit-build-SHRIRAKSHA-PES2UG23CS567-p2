
import pandas as pd


def reconcile(expected, collections):

    issues = []

    def add_issue(rider, shipment, exp, collected, reason):
        issues.append({
            "Rider": rider,
            "Shipment": shipment,
            "Expected": exp,
            "Collected": collected,
            "Reason": reason
        })

    # 1. Create shipment lookup
    expected_lookup = expected.set_index("shipment_id").to_dict("index")

    # 2. Detect exact duplicate records
    duplicates = collections[
        collections.duplicated(keep="first")
    ]

    for _, row in duplicates.iterrows():
        shipment = row["shipment_id"]
        info = expected_lookup.get(shipment, {})

        add_issue(
            row["rider_id"],
            shipment,
            info.get("expected_amount", 0),
            row["amount"],
            "Exact duplicate record - excluded"
        )

    clean = collections.drop_duplicates().copy()

    # 3. Validate individual collection records
    for _, row in clean.iterrows():

        shipment = row["shipment_id"]
        rider = row["rider_id"]
        amount = row["amount"]

        info = expected_lookup.get(shipment)
        reasons = []

        if pd.isna(amount):
            reasons.append("Invalid amount - excluded")

        elif amount < 0:
            reasons.append("Negative amount - excluded")

        if row["mode"] not in ["CASH", "UPI"]:
            reasons.append("Invalid payment mode - excluded")

        if info is None:
            reasons.append("Unknown shipment")
            exp = 0

        else:
            exp = info["expected_amount"]

            if rider != info["rider_id"]:
                reasons.append(
                    f"Wrong rider - assigned to {info['rider_id']}"
                )

        if reasons:
            add_issue(
                rider,
                shipment,
                exp,
                amount,
                "; ".join(reasons)
            )

    # 4. Keep valid recorded payments
    valid = clean[
        clean["amount"].notna()
        & (clean["amount"] >= 0)
        & clean["mode"].isin(["CASH", "UPI"])
    ].copy()

    # 5. Aggregate collections by shipment and rider
    grouped = valid.groupby(
        ["shipment_id", "rider_id"]
    )["amount"].agg(["sum", "count"])

    # 6. Compare expected shipments with actual payments
    for _, row in expected.iterrows():

        shipment = row["shipment_id"]
        rider = row["rider_id"]
        exp = row["expected_amount"]

        key = (shipment, rider)

        if key in grouped.index:
            collected = grouped.loc[key, "sum"]
            count = grouped.loc[key, "count"]
        else:
            collected = 0
            count = 0

        reasons = []

        if count == 0 and exp > 0:
            reasons.append("Missing collection by assigned rider")

        elif collected < exp:
            reasons.append("Undercollection")

        elif collected > exp:
            if exp == 0:
                reasons.append("Unexpected collection for zero COD")
            else:
                reasons.append("Overcollection")

        if count > 1:
            reasons.append("Multiple collection records")

        if reasons:
            add_issue(
                rider,
                shipment,
                exp,
                collected,
                "; ".join(reasons)
            )

    # 7. Calculate rider-wise expected totals
    expected_totals = expected.groupby(
        "rider_id"
    )["expected_amount"].sum()

    # 8. Calculate rider-wise actual totals
    collected_totals = valid.groupby(
        "rider_id"
    )["amount"].sum()

    # 9. Combine all riders
    summary = pd.concat(
        [
            expected_totals.rename("Total Expected"),
            collected_totals.rename("Total Collected")
        ],
        axis=1
    ).fillna(0)

    # 10. Calculate difference
    summary["Difference"] = (
        summary["Total Collected"]
        - summary["Total Expected"]
    )

    summary = summary.reset_index().rename(
        columns={"rider_id": "Rider"}
    )

    # 11. Create mismatch report
    mismatches = pd.DataFrame(
        issues,
        columns=[
            "Rider",
            "Shipment",
            "Expected",
            "Collected",
            "Reason"
        ]
    )

    mismatches = mismatches.sort_values(
        ["Rider", "Shipment"]
    ).reset_index(drop=True)

    return summary, mismatches
