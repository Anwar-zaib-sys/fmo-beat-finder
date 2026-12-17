"""Build docs/status.json from the daily "Left Beats" Excel export.

RULE: every beat listed in the Excel is PENDING. Every other beat in the
project (docs/index.html map data) is DONE. The Excel is the single source of
truth; nothing from previous runs is carried over except the FMO <-> UC roster.

Excel format (one sheet, header row):  Sr# | FMO Name | UC Name | Beat Name

Usage:  python update_status.py [--delete] [--allow-empty] [file.xlsx]
"""
import datetime
import glob
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
STATUS_PATH = os.path.join(HERE, "status.json")
INDEX_PATH = os.path.join(HERE, "index.html")


class Fatal(Exception):
    pass


def norm(s):
    return re.sub(r"\s+", " ", str(s if s is not None else "")).strip()


def key(s):
    return norm(s).lower().replace(" ,", ",")


def nat_key(s):
    return [int(t) if t.isdigit() else t.lower() for t in re.split(r"(\d+)", s)]


def find_excel(arg):
    if arg:
        if os.path.isfile(arg):
            return arg
        raise Fatal(f"Excel file not found: {arg}")
    found = []
    for base in (REPO, HERE):
        found += glob.glob(os.path.join(base, "*.xlsx"))
    found = [f for f in found if not os.path.basename(f).startswith("~$")]
    if not found:
        raise Fatal("No .xlsx file found in the project folder. Put the Left Beats Excel next to update_status.bat.")
    pref = [f for f in found if os.path.basename(f).lower().startswith("left_beats")]
    return max(pref or found, key=os.path.getmtime)


def load_map_data():
    """UC -> set of beat names, from the map data embedded in index.html."""
    if not os.path.isfile(INDEX_PATH):
        raise Fatal("docs/index.html not found - cannot know the full beat list.")
    with open(INDEX_PATH, encoding="utf8") as f:
        m = re.search(r"const DATA=(\{.*?\});", f.read())
    if not m:
        raise Fatal("Could not read beat data from docs/index.html.")
    ucs = json.loads(m.group(1)).get("ucs", {})
    return {uc: [b["n"] for b in v.get("sb", [])] for uc, v in ucs.items()}


def load_previous():
    if not os.path.isfile(STATUS_PATH):
        return {}
    try:
        with open(STATUS_PATH, encoding="utf8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return {}


def read_rows(xlsx):
    import openpyxl

    try:
        wb = openpyxl.load_workbook(xlsx, data_only=True, read_only=True)
    except PermissionError:
        raise Fatal("Cannot open the Excel file - close it in Excel and run again.")
    except Exception as e:
        raise Fatal(f"Cannot read Excel file ({e}).")
    rows = []
    try:
        for ws in wb.worksheets:
            col = None
            for r in ws.iter_rows(values_only=True):
                cells = [norm(c).lower() for c in r]
                if col is None:
                    # header detection (flexible about order / extra columns)
                    try:
                        col = (
                            next(i for i, c in enumerate(cells) if c.startswith("fmo")),
                            next(i for i, c in enumerate(cells) if c.startswith("uc")),
                            next(i for i, c in enumerate(cells) if c.startswith("beat")),
                        )
                    except StopIteration:
                        pass
                    continue
                fi, ui, bi = col
                if max(col) >= len(r):
                    continue
                fmo, uc, beat = norm(r[fi]), norm(r[ui]), norm(r[bi])
                if fmo and uc and beat:
                    rows.append((fmo, uc, beat.upper()))
    finally:
        wb.close()
    return rows


def week_text(d):
    mon = d - datetime.timedelta(days=d.weekday())
    sun = mon + datetime.timedelta(days=6)
    f = lambda x: f"{x.day:02d} {x.strftime('%b %Y')}"
    return f"{f(mon)} to {f(sun)}"


def main():
    args = sys.argv[1:]
    delete_after = "--delete" in args
    allow_empty = "--allow-empty" in args
    files = [a for a in args if not a.startswith("--")]

    xlsx = find_excel(files[0] if files else None)
    beats_by_uc = load_map_data()
    uc_lookup = {key(u): u for u in beats_by_uc}
    prev = load_previous()

    rows = read_rows(xlsx)
    if not rows and not allow_empty:
        raise Fatal(
            "No data rows found (expected columns: FMO Name, UC Name, Beat Name).\n"
            "Nothing was changed. If every beat is really done, run with --allow-empty."
        )

    warnings = []
    left_by_uc = {}
    uc_owner_xl = {}
    for fmo, uc, beat in rows:
        canon = uc_lookup.get(key(uc))
        if not canon:
            warnings.append(f"Unknown UC in Excel (kept as-is): '{uc}'")
            canon = uc
        elif beat not in beats_by_uc[canon]:
            warnings.append(f"Beat {beat} not on map for {canon} (kept)")
        left_by_uc.setdefault(canon, set()).add(beat)
        uc_owner_xl[canon] = fmo

    # FMO roster: previous assignments, overridden by whatever the Excel says
    roster = {}
    for f in prev.get("fmos", []):
        roster[f["name"]] = [u for u in f.get("ucs", [])]
    for uc, fmo in uc_owner_xl.items():
        for name, ucs in roster.items():
            if name != fmo and uc in ucs:
                ucs.remove(uc)
        roster.setdefault(fmo, [])
        if uc not in roster[fmo]:
            roster[fmo].append(uc)

    fmos = []
    for name in sorted(roster, key=str.lower):
        ucs = roster[name]
        total = sum(len(set(beats_by_uc.get(u, []))) or len(left_by_uc.get(u, ())) for u in ucs)
        left = sum(len(left_by_uc.get(u, ())) for u in ucs)
        total = max(total, left)
        if not ucs and not left:
            continue
        fmos.append({"name": name, "ucs": ucs, "total": total, "done": total - left, "left": left})

    now = datetime.datetime.now()
    m = re.search(r"(\d{4})-(\d{2})-(\d{2})", os.path.basename(xlsx))
    try:
        fdate = datetime.date(*map(int, m.groups())) if m else now.date()
    except ValueError:
        fdate = now.date()
    updated = f"{now.day} {now.strftime('%b %Y')}, {now.strftime('%I:%M %p').lstrip('0')}"

    out = {
        "week": week_text(fdate),
        "updated": updated,
        "source": os.path.basename(xlsx),
        "fmos": fmos,
        "left": {uc: sorted(b, key=nat_key) for uc, b in sorted(left_by_uc.items())},
    }
    tmp = STATUS_PATH + ".tmp"
    with open(tmp, "w", encoding="utf8") as f:
        json.dump(out, f, separators=(",", ":"), ensure_ascii=False)
    os.replace(tmp, STATUS_PATH)

    total_left = sum(len(v) for v in out["left"].values())
    total_all = sum(len(set(v)) for v in beats_by_uc.values())
    print(f"Source : {os.path.basename(xlsx)}  ({len(rows)} rows)")
    print(f"Week   : {out['week']} | Updated: {updated}")
    print(f"FMOs   : {len(fmos)} | UCs with pending: {len(out['left'])}")
    print(f"Beats  : {total_left} PENDING (from Excel) | rest marked DONE")
    for w in warnings:
        print("WARNING:", w)
    print(f"Wrote  : {STATUS_PATH}")

    if delete_after:
        try:
            os.remove(xlsx)
            print(f"Deleted: {os.path.basename(xlsx)}")
        except OSError as e:
            print(f"Warning: could not delete {os.path.basename(xlsx)} ({e})")


if __name__ == "__main__":
    try:
        main()
    except Fatal as e:
        print(f"\nERROR: {e}")
        sys.exit(1)
    except ImportError:
        print("\nERROR: openpyxl is missing. Run:  python -m pip install openpyxl")
        sys.exit(1)
