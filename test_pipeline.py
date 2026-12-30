import unittest
import pandas as pd
from pipeline import calculate

class InventoryTests(unittest.TestCase):
    def setUp(self):
        self.activity = pd.DataFrame([dict(record_id="A1", month="2025-01", site="North",
            activity="Fleet diesel", supplier="Internal", quantity="1000", unit="L",
            factor_id="D", evidence_id="E1")])
        self.factors = pd.DataFrame([dict(factor_id="D", activity="Fleet diesel", unit="L",
            kg_per_unit="2.68", scope="Scope 1", vintage="2025", source="Training")])
        self.evidence = pd.DataFrame([dict(evidence_id="E1", review_state="Reviewed", document_type="Invoice")])

    def result(self):
        return calculate(self.activity, self.factors, self.evidence)

    def test_unit_conversion(self):
        r = self.result().iloc[0]
        self.assertEqual(r.status, "Accepted")
        self.assertAlmostEqual(r.emissions_t, 2.68)

    def test_missing_evidence_is_provisional(self):
        self.activity.loc[0, "evidence_id"] = ""
        r = self.result().iloc[0]
        self.assertEqual(r.status, "Provisional")
        self.assertAlmostEqual(r.emissions_t, 2.68)

    def test_wrong_unit_is_quarantined(self):
        self.activity.loc[0, "unit"] = "kg"
        r = self.result().iloc[0]
        self.assertEqual(r.status, "Quarantined")
        self.assertTrue(pd.isna(r.emissions_t))

    def test_duplicate_ids_quarantine_all_copies(self):
        self.activity = pd.concat([self.activity, self.activity], ignore_index=True)
        self.assertTrue(self.result().status.eq("Quarantined").all())

    def test_unknown_factor_and_negative_quantity(self):
        self.activity.loc[0, ["factor_id", "quantity"]] = ["unknown", "-1"]
        r = self.result().iloc[0]
        self.assertIn("Unknown factor", r.issues)
        self.assertIn("Invalid quantity", r.issues)

    def test_reference_keys_must_be_unique(self):
        self.factors = pd.concat([self.factors, self.factors], ignore_index=True)
        with self.assertRaises(ValueError):
            self.result()

    def test_zero_is_valid(self):
        self.activity.loc[0, "quantity"] = "0"
        self.assertEqual(self.result().iloc[0].emissions_t, 0)

    def test_activity_mismatch(self):
        self.activity.loc[0, "activity"] = "Gas heating"
        self.assertEqual(self.result().iloc[0].status, "Quarantined")

    def test_period_validation(self):
        self.activity.loc[0, "month"] = "2025-13"
        self.assertEqual(self.result().iloc[0].status, "Quarantined")

if __name__ == "__main__":
    unittest.main()
