from copy import deepcopy
from pathlib import Path
import unittest

from openpyxl import load_workbook
from build import band, load, validate

ROOT = Path(__file__).resolve().parents[1]

class AssessmentTests(unittest.TestCase):
    def setUp(self):
        self.data, self.evidence = load()

    def test_baseline(self):
        self.assertEqual(dict(validate(self.data, self.evidence)), {"Effective":3,"Partial":4,"Gap":1})
        self.assertEqual(sum(band(r[7]*r[8]) == "High" for r in self.data["risks"]), 4)

    def test_rejects_missing_evidence(self):
        self.evidence.pop("E-07")
        with self.assertRaisesRegex(ValueError, "Bad evidence"):
            validate(self.data, self.evidence)

    def test_rejects_overstated_residual(self):
        self.data["risks"][-1][7:9] = [5, 5]
        with self.assertRaisesRegex(ValueError, "Residual score"):
            validate(self.data, self.evidence)

    def test_rejects_broken_plan_links(self):
        self.data["actions"][0][2] = "C-05"
        with self.assertRaisesRegex(ValueError, "Broken remediation"):
            validate(self.data, self.evidence)

    def test_rejects_mitigation_without_action(self):
        self.data["actions"].pop()
        with self.assertRaisesRegex(ValueError, "Missing remediation"):
            validate(self.data, self.evidence)

    def test_rejects_duplicate_identifiers(self):
        self.data["controls"].append(deepcopy(self.data["controls"][0]))
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            validate(self.data, self.evidence)

    def test_threshold_boundaries(self):
        self.assertEqual([band(i) for i in (1, 5, 6, 11, 12, 19, 20, 25)],
                         ["Low", "Low", "Moderate", "Moderate", "High", "High", "Critical", "Critical"])

    def test_workbook_artifact(self):
        with (ROOT / "grc-workpapers.xlsx").open("rb") as stream:
            wb = load_workbook(stream)
            self.assertEqual(wb.sheetnames, ["Start Here", "Assets", "Control Tests", "Risks", "Actions", "Evidence"])
            self.assertEqual(wb["Risks"]["K2"].value, "=I2*J2")
            self.assertEqual(wb["Actions"]["E2"].value.date().isoformat(), "2026-12-18")
            wb.close()

    def test_report_artifacts(self):
        self.assertIn("R-01", (ROOT / "docs/executive.html").read_text())
        self.assertIn("2.12.3.5", (ROOT / "docs/controls.html").read_text())

if __name__ == "__main__":
    unittest.main()
