"""Build the fictional GRC workpapers and executive report."""
from collections import Counter
from datetime import date
import html
import json
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.formatting.rule import CellIsRule
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.utils import get_column_letter

ROOT = Path(__file__).resolve().parent
NAVY = "10273B"
TEAL = "087E78"


def load():
    return (json.loads((ROOT / "data/assessment.json").read_text()),
            json.loads((ROOT / "evidence/workpapers.json").read_text()))


def band(score):
    return "Critical" if score >= 20 else "High" if score >= 12 else "Moderate" if score >= 6 else "Low"


def validate(d, evidence):
    def index(group):
        rows = d[group]
        result = {r[0]: r for r in rows}
        if len(result) != len(rows):
            raise ValueError(f"Duplicate identifier in {group}")
        return result
    assets, controls, risks = map(index, ("assets", "controls", "risks"))
    actions = index("actions")
    as_of = date.fromisoformat(d["snapshot"])
    for control in controls.values():
        if control[5] not in evidence or control[6] not in {"Effective", "Partial", "Gap"}:
            raise ValueError(f"Bad evidence or status: {control[0]}")
    for risk in risks.values():
        if risk[1] not in assets or risk[2] not in controls:
            raise ValueError(f"Broken risk traceability: {risk[0]}")
        if any(type(s) is not int or not 1 <= s <= 5 for s in risk[5:9]):
            raise ValueError(f"Invalid score: {risk[0]}")
        if risk[7] * risk[8] > risk[5] * risk[6]:
            raise ValueError(f"Residual score exceeds inherent score: {risk[0]}")
        if risk[9] == "Mitigate" and not any(p[1] == risk[0] for p in actions.values()):
            raise ValueError(f"Missing remediation: {risk[0]}")
    for action in actions.values():
        if action[1] not in risks or risks[action[1]][2] != action[2]:
            raise ValueError(f"Broken remediation mapping: {action[0]}")
        if date.fromisoformat(action[4]) < as_of:
            raise ValueError(f"Baseline action predates the assessment: {action[0]}")
    return Counter(c[6] for c in controls.values())


def sheet(wb, name, headers, rows, widths):
    ws = wb.create_sheet(name)
    ws.append(headers)
    for row in rows:
        ws.append(row)
    for col, width in enumerate(widths, 1):
        ws.column_dimensions[get_column_letter(col)].width = width
    ws.row_dimensions[1].height = 29
    for cell in ws[1]:
        cell.fill = PatternFill("solid", fgColor=NAVY)
        cell.font = Font(color="FFFFFF", bold=True)
        cell.alignment = Alignment(vertical="center", wrap_text=True)
    for row in ws.iter_rows(min_row=2):
        ws.row_dimensions[row[0].row].height = 59
        for cell in row:
            cell.fill = PatternFill("solid", fgColor="EAF4F4" if cell.row % 2 == 0 else "FFFFFF")
            cell.alignment = Alignment(vertical="center", wrap_text=True)
            if cell.column == 1:
                cell.font = Font(color=TEAL, bold=True)
    ws.freeze_panes = "B2"
    ws.auto_filter.ref = ws.dimensions
    ws.sheet_view.showGridLines = False
    return ws


def workbook(d, evidence, counts):
    wb = Workbook()
    wb.remove(wb.active)
    wb.properties.creator = "Fictional GRC Portfolio"
    sheet(wb, "Start Here", ["Assessment summary", "Details"], [
        ["Organization", d["organization"]], ["Assessment date", d["snapshot"]],
        ["Scope", "Five synthetic systems. Eight selected control tests. Not a full audit."],
        ["Control results", f"{counts['Effective']} effective, {counts['Partial']} partial, {counts['Gap']} gap on sampled evidence."],
        ["Residual priority", "Four high risks and one moderate risk. No risk formally accepted."],
        ["Top decisions", "Fund log retention and close vendor access gaps; then validate restore capability."],
        ["Scoring", "Likelihood × impact, each 1–5. Low 1–5; moderate 6–11; high 12–19; critical 20–25."],
        ["Evidence", "E-IDs refer to synthetic workpapers. Findings apply only to the sample."],
        ["Status", "Remediation is proposed; no closure is claimed."],
        ["Read next", "Assets → Control Tests → Risks → Actions → Evidence."],
    ], [29, 110])
    sheet(wb, "Assets", ["ID", "Asset", "Owner", "Criticality", "Data or function"], d["assets"], [12,35,24,16,48])
    sheet(wb, "Control Tests", ["Test", "NCA ECC reference", "Control focus", "Owner", "Test procedure", "Evidence", "Result", "Finding"],
          d["controls"], [12,18,32,25,61,15,17,60])
    rows = []
    for i, r in enumerate(d["risks"], 2):
        rows.append([*r[:7], f"=F{i}*G{i}", r[7], r[8], f"=I{i}*J{i}",
                     f'=IF(K{i}>=20,"Critical",IF(K{i}>=12,"High",IF(K{i}>=6,"Moderate","Low")))',
                     *r[9:]])
    ws = sheet(wb, "Risks", ["Risk", "Asset", "Control", "Risk scenario", "Owner", "Inherent L", "Inherent I", "Inherent score", "Residual L", "Residual I", "Residual score", "Band", "Treatment", "Scoring rationale"],
          rows, [12,12,12,55,25,16,16,16,16,16,16,16,16,60])
    ws.conditional_formatting.add(f"K2:K{ws.max_row}", CellIsRule(operator="greaterThanOrEqual", formula=["12"],
                                  fill=PatternFill("solid", fgColor="FBE2D5")))
    valid = DataValidation(type="whole", operator="between", formula1=1, formula2=5, showErrorMessage=True)
    valid.error = "Use an integer from 1 to 5."
    ws.add_data_validation(valid)
    for col in "FGIJ":
        valid.add(f"{col}2:{col}{ws.max_row}")
    data = [[*r[:4], date.fromisoformat(r[4]), *r[5:]] for r in d["actions"]]
    aw = sheet(wb, "Actions", ["Action", "Risk", "Control", "Owner", "Due", "Status", "Remediation", "Closure evidence"],
               data, [12,12,12,25,15,16,56,76])
    for row in range(2, aw.max_row + 1):
        aw[f"E{row}"].number_format = "yyyy-mm-dd"
    sheet(wb, "Evidence", ["ID", "Type", "Sample", "Observation", "Limitation"],
          [[k, v["type"], v["sample"], v["observation"], v["limitation"]] for k, v in evidence.items()],
          [13,33,61,75,66])
    wb.save(ROOT / "grc-workpapers.xlsx")


def report(d, counts):
    esc = html.escape
    ranked = sorted(d["risks"], key=lambda r: (-(r[7]*r[8]), r[0]))
    risk_rows = "".join(f"<tr><td>{r[0]}</td><td>{esc(r[3])}</td><td>{esc(r[4])}</td><td>{r[5]*r[6]} → {r[7]*r[8]}</td><td>{band(r[7]*r[8])}</td></tr>" for r in ranked)
    control_rows = "".join(f"<tr><td>{c[0]}</td><td>{c[1]}</td><td>{esc(c[2])}</td><td>{c[5]}</td><td>{c[6]}</td><td>{esc(c[7])}</td></tr>" for c in d["controls"])
    head = """<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Fable Quay | GRC Assessment</title><style>
*{box-sizing:border-box}body{margin:0;background:#edf3f6;color:#142b40;font:17px/1.45 system-ui,sans-serif}
main{max-width:1250px;margin:auto;padding:34px 45px}h1{font-size:42px;line-height:1.1;margin:10px 0}
h2{font-size:25px;margin:24px 0 9px}header{background:#10273b;color:white;padding:25px 32px;border-radius:16px}
small{font-size:13px;letter-spacing:.14em;color:#9fe8dd;font-weight:bold}header p{margin:6px 0}
.cards{display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin-top:16px}
.card{background:white;border-left:4px solid #087e78;border-radius:9px;padding:13px 19px}.card strong{display:block;font-size:30px}
table{border-collapse:collapse;background:white;width:100%;font-size:15px}th,td{text-align:left;padding:10px 12px;border-bottom:1px solid #d8e4e9}
th{background:#e2eaef}footer{font-size:13px;margin-top:14px;color:#344b5e}a{color:#087e78}
@media(max-width:650px){main{padding:15px}.cards{grid-template-columns:1fr 1fr}h1{font-size:30px}}
</style><main>"""
    cards = [(5, "Assets"), (len(d["controls"]), "Control tests"),
             (sum(band(r[7]*r[8])=="High" for r in ranked), "High residual risks"), (len(d["actions"]), "Planned actions")]
    intro = f"<header><small>PORTFOLIO SIMULATION · SYNTHETIC DATA ONLY</small><h1>Cybersecurity Risk Assessment</h1><p>{esc(d['organization'])} · {d['snapshot']}</p></header>"
    metrics = '<div class="cards">' + "".join(f'<div class="card"><strong>{n}</strong>{label}</div>' for n, label in cards) + "</div>"
    table = lambda columns, rows: "<table><thead><tr>" + "".join(f"<th>{c}</th>" for c in columns) + "</tr></thead><tbody>" + rows + "</tbody></table>"
    reports = {
        "executive": metrics + "<h2>Residual risk priorities</h2>" + table(["Risk","Scenario","Owner","Inherent → residual","Band"], risk_rows) + "<h2>Decisions requested</h2><p>Prioritize vendor access expiry, fund 12-month log retention and commission a controlled restore test. Require evidence and owner review before closing each action.</p>",
        "controls": f"<h2>Control testing · {counts['Effective']} effective · {counts['Partial']} partial · {counts['Gap']} gap</h2>" + table(["Test","NCA ECC","Topic","Evidence","Result","Finding"], control_rows),
    }
    for name, body in reports.items():
        (ROOT / "docs" / (name + ".html")).write_text(head + intro + body + "<footer>Selected evidence only. This is not a certification, audit opinion, or claim of NCA compliance.</footer></main></html>", encoding="utf-8")


if __name__ == "__main__":
    d, evidence = load()
    counts = validate(d, evidence)
    workbook(d, evidence, counts)
    report(d, counts)
    print(f"Validated {len(d['controls'])} control tests, {len(d['risks'])} risks, {len(d['actions'])} actions and {len(evidence)} evidence records.")
