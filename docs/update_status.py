import glob
import json
import os
import re
import sys
import openpyxl

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
ROOT = os.path.dirname(REPO)


def find_excel(arg=None):
    if arg:
        if os.path.isfile(arg):
            return arg
        raise FileNotFoundError(f"Excel file not found: {arg}")
    candidates = (
        glob.glob(os.path.join(REPO, "Left_Beats*.xlsx"))
        + glob.glob(os.path.join(HERE, "Left_Beats*.xlsx"))
        + glob.glob(os.path.join(ROOT, "Left_Beats*.xlsx"))
        + glob.glob(os.path.join(REPO, "*.xlsx"))
        + glob.glob(os.path.join(HERE, "*.xlsx"))
    )
    candidates = [c for c in candidates if not os.path.basename(c).startswith("~$")]
    if not candidates:
        raise FileNotFoundError("No .xlsx report found. Pass the file path as an argument.")
    return max(candidates, key=os.path.getmtime)


def load_known_ucs():
    for base in (ROOT, REPO):
        gj_path = os.path.join(base, "operational-beats-gujjar-khan.geojson")
        if os.path.isfile(gj_path):
            try:
                with open(gj_path, encoding="utf8") as f:
                    gj = json.load(f)
                return sorted(
                    {
                        feat["properties"]["area_name"].strip()
                        for feat in gj["features"]
                        if feat["properties"].get("layer") == "sanitation_beat"
                    },
                    key=len,
                    reverse=True,
                )
            except OSError:
                pass
    idx_path = os.path.join(HERE, "index.html")
    if os.path.isfile(idx_path):
        try:
            with open(idx_path, encoding="utf8") as f:
                m = re.search(r"const DATA=(\{.*?\});", f.read())
            if m:
                data = json.loads(m.group(1))
                return sorted(data.get("ucs", {}).keys(), key=len, reverse=True)
        except (OSError, ValueError):
            pass
    return []


def nat_key(s):
    return [int(t) if t.isdigit() else t.lower() for t in re.split(r"(\d+)", s)]


def parse_meta(text):
    text = str(text or "")
    week = ""
    updated = ""
    m_w = re.search(r"(\d{1,2}\s+\w+\s+\d{4}\s+to\s+\d{1,2}\s+\w+\s+\d{4})", text, re.I)
    if m_w:
        week = m_w.group(1).strip()
    m_u = re.search(r"Last updated:\s*([^|]+?)(?:\s+Excel|\s*\||$)", text, re.I)
    if m_u:
        updated = m_u.group(1).strip()
    return week, updated


def extract_ucs(assigned_text, known_ucs):
    s = str(assigned_text or "")
    if "·" in s:
        s = s.split("·", 1)[1]
    found = []
    rem = s
    for uc in known_ucs:
        if uc in rem:
            found.append(uc)
            rem = rem.replace(uc, "")
    return found


def main():
    args = sys.argv[1:]
    delete_after = "--delete" in args
    file_args = [a for a in args if a != "--delete"]
    xlsx = find_excel(file_args[0] if file_args else None)
    known_ucs = load_known_ucs()
    wb = openpyxl.load_workbook(xlsx, data_only=True)

    week, updated = "", ""
    fmos = []
    left_by_uc = {}

    if "Summary" in wb.sheetnames:
        ws = wb["Summary"]
        week, updated = parse_meta(ws.cell(2, 1).value)
        for row in ws.iter_rows(min_row=5, values_only=True):
            sr, name, office, assigned, uc_cnt, total, done, left, act, sheet = (
                list(row) + [None] * 10
            )[:10]
            if not name or str(name).upper().startswith("TOTAL"):
                continue
            name = str(name).strip()
            ucs = extract_ucs(assigned, known_ucs)
            fmos.append(
                {
                    "name": name,
                    "ucs": ucs,
                    "total": int(total or 0),
                    "done": int(done or 0),
                    "left": int(left or 0),
                }
            )

    fmo_map = {f["name"]: f for f in fmos}
    for sname in wb.sheetnames:
        if sname == "Summary":
            continue
        ws = wb[sname]
        for row in ws.iter_rows(min_row=5, values_only=True):
            if len(row) < 3 or not row[1] or not row[2]:
                continue
            beat = str(row[1]).strip()
            uc = str(row[2]).strip()
            left_by_uc.setdefault(uc, set()).add(beat)
            if sname in fmo_map and uc not in fmo_map[sname]["ucs"]:
                fmo_map[sname]["ucs"].append(uc)

    wb.close()

    left_sorted = {uc: sorted(beats, key=nat_key) for uc, beats in sorted(left_by_uc.items())}
    out = {
        "week": week,
        "updated": updated,
        "source": os.path.basename(xlsx),
        "fmos": fmos,
        "left": left_sorted,
    }
    out_path = os.path.join(HERE, "status.json")
    with open(out_path, "w", encoding="utf8") as f:
        json.dump(out, f, separators=(",", ":"), ensure_ascii=False)

    total_left = sum(len(v) for v in left_sorted.values())
    print(f"Source: {os.path.basename(xlsx)}")
    print(f"Week: {week} | Updated: {updated}")
    print(f"FMOs: {len(fmos)} | UCs with pending beats: {len(left_sorted)} | Pending beats: {total_left}")
    print(f"Wrote: {out_path} ({os.path.getsize(out_path) // 1024} KB)")

    if delete_after:
        try:
            os.remove(xlsx)
            print(f"Deleted: {os.path.basename(xlsx)}")
        except OSError as e:
            print(f"Warning: Could not delete {os.path.basename(xlsx)} ({e})")
            sys.exit(1)


if __name__ == "__main__":
    main()
