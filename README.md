# Data Analyst Intern Assessment: CP Profiling, CRM Funnel & Conversion Plan

## Deliverables (`outputs/`)
| File | What it is | How to use |
|---|---|---|
| `CP_CRM_Analysis_Report.docx` / `.pdf` | Submission report: summary, data quality, CP profiling & IDs, funnel, locality/RM, dashboard, 5-point plan, CRM roadmap | Upload the .docx to Google Drive → Open with Google Docs → Share → "Anyone with the link can view" |
| `CRM_Dashboard.html` | Interactive 4-page dashboard with filters for month, locality, RM, CP type, CP ID and booking status | Double-click to open in any browser. Also published at https://claude.ai/artifact/VH9p9Z3vX4jtSdaw5LJnEM (private until you share it) |
| `CRM_Analysis_Workbook.xlsx` | Formula-driven dashboard (yellow filter cells), CP leaderboard for all 240 CPs, segments, funnel and driver analysis, locality/RM, data quality log, data dictionary, cleaned visits | Upload to Google Sheets to get a dashboard link (the formulas and dropdowns carry over) |
| `Interview_Walkthrough_15min.md` | Talk track for the 15-minute call, plus likely questions | Read before the interview |
| `img/` | Report charts and dashboard screenshots | |

## Reproduce (`analysis/`)
Python 3 with `openpyxl`, `xlsxwriter` and `matplotlib` (pandas is not required):
```
python analysis/engine.py          # clean data, compute metrics, segments, tests -> results.json, visits_clean.json
python analysis/impact.py          # action-plan estimates -> impact.json
python analysis/charts.py          # report charts
python analysis/build_workbook.py  # Excel / Google Sheets workbook
python analysis/build_dashboard.py # HTML dashboard
python analysis/build_report.py    # outputs/report.html (report source)
python analysis/html_to_docx.py    # -> CP_CRM_Analysis_Report.docx (python-docx)
msedge --headless --print-to-pdf=outputs/CP_CRM_Analysis_Report.pdf outputs/report.html   # -> PDF
python analysis/reconcile.py       # independent recount from the source file vs every reported figure
```
`analysis/source_data.xlsx` is an unmodified copy of the provided dataset.
