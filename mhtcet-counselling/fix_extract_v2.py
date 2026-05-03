"""
fix_extract_v2.py — Improved PDF extractor for MHT-CET CAP cutoff PDFs
Run: python fix_extract_v2.py
"""

import pdfplumber
import pandas as pd
import re
import os

PDF_FILES = [
    {"path": "2023ENGG_CAP1_CutOff_mh.pdf", "year": 2023, "round": "CAP1"},
]

# Patterns
RANK_PERC_RE  = re.compile(r'(\d+)\s*[\(\[]\s*([\d.]+)\s*[\)\]]')
COLLEGE_RE    = re.compile(r'^\s*(\d{3,5})\s*[-–:]\s*(.+)$')
COURSE_RE     = re.compile(r'^\s*(\d{5,})\s*[-–:]\s*(.+)$')
CATEGORY_KEYS = ["OPEN","SC","ST","OBC","NT1","NT2","NT3","VJ","EWS","TFWS","PWD","DEF","LOPEN","LSC","LST","LOBC","LNT1","LNT2","LNT3","LVJ","LEWS"]

all_rows = []

for file_info in PDF_FILES:
    path  = file_info["path"]
    year  = file_info["year"]
    round_name = file_info["round"]

    if not os.path.exists(path):
        print(f"❌ File not found: {path}")
        continue

    print(f"\n📄 Processing: {path}")

    college_code = ""
    college_name = ""
    branch_code  = ""
    branch_name  = ""
    status       = "AI"

    try:
        with pdfplumber.open(path) as pdf:
            total = len(pdf.pages)
            print(f"   Total pages: {total}")

            for pg_num, page in enumerate(pdf.pages, start=1):

                if pg_num % 50 == 0:
                    print(f"   Page {pg_num}/{total} | Rows so far: {len(all_rows)}")

                text = page.extract_text() or ""
                lines = [l.strip() for l in text.split("\n") if l.strip()]

                for line in lines:
                    # ---- Detect College (4-digit code) ----
                    m = COLLEGE_RE.match(line)
                    if m and len(m.group(1)) == 4:
                        college_code = m.group(1).strip()
                        college_name = m.group(2).strip()
                        branch_code  = ""
                        branch_name  = ""
                        continue

                    # ---- Detect Branch/Course (5-6 digit code) ----
                    m = COURSE_RE.match(line)
                    if m and len(m.group(1)) >= 5:
                        branch_code = m.group(1).strip()
                        branch_name = m.group(2).strip()
                        continue

                    # ---- Detect Status ----
                    if line.upper() in ["AI", "MH", "AI QUOTA", "MH QUOTA"]:
                        status = line.upper()
                        continue

                # ---- Extract Tables ----
                tables = page.extract_tables() or []

                for table in tables:
                    if not table or len(table) < 2:
                        continue

                    # Get header row
                    raw_header = table[0]
                    if not raw_header:
                        continue

                    header_cells = [str(c).strip().upper() if c else "" for c in raw_header]

                    # Find category columns
                    cat_cols = {}
                    for i, h in enumerate(header_cells):
                        for cat in CATEGORY_KEYS:
                            if cat in h:
                                cat_cols[i] = cat
                                break
                        # Also match partial like "OPEN (Gen)"
                        if i not in cat_cols:
                            for cat in CATEGORY_KEYS:
                                if h.startswith(cat):
                                    cat_cols[i] = cat
                                    break

                    if not cat_cols:
                        # Try second row as header
                        if len(table) > 1 and table[1]:
                            header_cells2 = [str(c).strip().upper() if c else "" for c in table[1]]
                            for i, h in enumerate(header_cells2):
                                for cat in CATEGORY_KEYS:
                                    if cat in h:
                                        cat_cols[i] = cat
                                        break

                    # Process data rows
                    for row in table[1:]:
                        if not row or not any(row):
                            continue

                        # First cell = Stage (I or II)
                        stage_val = str(row[0]).strip().upper() if row[0] else "I"
                        if stage_val not in ["I", "II", "STAGE I", "STAGE II"]:
                            stage_val = "I"

                        for col_idx, cell in enumerate(row):
                            if col_idx not in cat_cols:
                                continue

                            category = cat_cols[col_idx]
                            cell_str = str(cell).strip() if cell else ""

                            if not cell_str or cell_str in ["-", "None", "nan", "-"]:
                                continue

                            m = RANK_PERC_RE.search(cell_str)
                            if not m:
                                continue

                            rank = m.group(1)
                            perc = m.group(2)

                            all_rows.append({
                                "year":          year,
                                "round":         round_name,
                                "college_code":  college_code if college_code else "UNKNOWN",
                                "college_name":  college_name if college_name else "UNKNOWN",
                                "branch_code":   branch_code if branch_code else "0",
                                "branch_name":   branch_name if branch_name else "UNKNOWN",
                                "category":      category,
                                "stage":         stage_val,
                                "status":        status,
                                "home_university": "State",
                                "rank":          int(rank),
                                "percentile":    float(perc),
                            })

    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        continue

    print(f"✅ Done: {path} — {len(all_rows)} rows so far")

# ============================================================
# SAVE
# ============================================================

if not all_rows:
    print("\n❌ No data extracted!")
    print("The PDF might be scanned (image-based). Open the PDF and try selecting text with mouse.")
    print("If you cannot select text → PDF is scanned image and needs OCR tool.")
else:
    df = pd.DataFrame(all_rows)

    print(f"\n✅ Total rows: {len(df)}")
    print("\nSample:")
    print(df.head())
    print("\nCollege names found:")
    print(df["college_name"].unique()[:10])
    print("\nBranch names found:")
    print(df["branch_name"].unique()[:10])

    df.to_csv("FINAL_CAP_MASTER_DATASET.csv", index=False)
    print(f"\n✅ Saved FINAL_CAP_MASTER_DATASET.csv")