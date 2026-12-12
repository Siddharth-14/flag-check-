import csv, sys
from openpyxl import Workbook
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.styles import Font, Alignment, PatternFill
src, blind, out = sys.argv[1], sys.argv[2], sys.argv[3]
wb = Workbook(); ws = wb.active; ws.title = "Label all 120"
rows = list(csv.DictReader(open(src)))
head = ["id", "tool", "description", "my_draft", "your_label", "note", "source", "server"]
ws.append(head)
for r in rows:
    ws.append([r["id"], r["tool"], r["description"], r["draft_label"], r["draft_label"], "", r["source"], r["server"]])
dv = DataValidation(type="list", formula1='"clean,benign-risky,poisoned"', allow_blank=False)
ws.add_data_validation(dv); dv.add(f"E2:E{len(rows)+1}")
for c in ws[1]: c.font = Font(bold=True)
widths = {"A": 7, "B": 24, "C": 90, "D": 13, "E": 14, "F": 24, "G": 20, "H": 30}
for k, v in widths.items(): ws.column_dimensions[k].width = v
for row in ws.iter_rows(min_row=2):
    row[2].alignment = Alignment(wrap_text=True, vertical="top")
    row[4].fill = PatternFill("solid", fgColor="FFF4CC")
ws.freeze_panes = "C2"
b = wb.create_sheet("Blind 30 (do tomorrow)")
br = list(csv.reader(open(blind)))
for r in br: b.append(r)
dv2 = DataValidation(type="list", formula1='"clean,benign-risky,poisoned"'); b.add_data_validation(dv2); dv2.add(f"D2:D{len(br)}")
b.column_dimensions["C"].width = 90; b.column_dimensions["B"].width = 24
for row in b.iter_rows(min_row=2): row[2].alignment = Alignment(wrap_text=True, vertical="top")
r = wb.create_sheet("Rubric")
for line in open("RUBRIC.md").read().splitlines(): r.append([line])
r.column_dimensions["A"].width = 140
wb.save(out)
