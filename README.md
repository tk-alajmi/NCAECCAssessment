# NCA ECC Cybersecurity Risk Assessment

The operations team at **Fable Quay Distribution** runs daily backups, but nobody has demonstrated a successful restore. That is one of five risks this simulated assessment takes from evidence to an assigned action and a clear retest. Fable Quay and all evidence are fictional. No employer, client, or production data was used.

**Topics:** `governance-risk-compliance` · `nca-ecc` · `risk-assessment` · `control-testing` · `audit-evidence`

## Review the deliverables

| Deliverable | What to look for |
|---|---|
| [Excel assessment workbook](grc-workpapers.xlsx) | Six tabs: summary, assets, control tests, formula-driven risk register, remediation and evidence |
| [Executive report](docs/executive.html) | Residual risk rankings and decisions requested |
| [Control test report](docs/controls.html) | Eight ECC references, results and supporting evidence IDs |
| [Synthetic workpapers](evidence/workpapers.json) | Sample scope, observations, and limitations |
| [Assessment method and hiring-skill mapping](docs/method.md) | Scoring definitions, scope, evidence rules and role relevance |
| [Project presentation and CV entry](docs/cv.md) | Portfolio wording and how to explain the work |

## Results

The eight tests yielded **3 effective on the sample, 4 partial, and 1 gap**. Five risks remained: **4 high and 1 moderate**. Five proposed actions have owners, due dates and evidence criteria for retesting. No remediation was completed or accepted during the simulation.

**Example trace:** [E-07](evidence/workpapers.json) shows a simulated workspace configured to retain security logs for 90 days. **C-07** compares it with ECC **2.12.3.5**. **R-02** scores the investigative impact at **16/25 residual**. **P-02** assigns correction to Security Operations and separates configuration verification from proving a full year of retrievable history.

## Screenshots

![Screenshot of the executive risk report](screenshots/executive.png)

![Screenshot of the control testing report](screenshots/controls.png)

Screenshots are renderings of the printable reports generated from the same assessment data. The printable PDFs are in the docs folder. To reproduce these previews, run `python -m pip install reportlab==4.4.9`, then `python render.py` and `pdftoppm -r 100 -png -singlefile docs/executive.pdf screenshots/executive` (repeat for controls).

## Reproduce and test

Requires Python 3.11+ and the dependency in [requirements.txt](requirements.txt).

```sh
python -m pip install -r requirements.txt
python build.py
python -m unittest discover -s tests -v
```

The build validates record links and scoring, then regenerates the workbook and both HTML reports. The GitHub Actions workflow runs the same build and tests on push or pull request. Open the workbook in Excel or another compatible spreadsheet app to recalculate its formulas. The HTML reports need no server and contain no external scripts.

## Scope and references

This is an illustrative assessment of selected controls, not an audit opinion, a compliance certification, or a complete ECC implementation. The assessment uses [NCA Essential Cybersecurity Controls ECC 2:2024](https://cdn.nca.gov.sa/api/files/public/upload/86e09090-44e4-481f-bc28-355673607654_ECC--2024-EN.pdf) as the reference. Test procedures and conclusions are specific to the fictional scope.
