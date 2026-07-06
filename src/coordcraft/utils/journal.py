import json
import os
from datetime import datetime

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
FETCHES_DIR = os.path.join(PROJECT_ROOT, "data", "fetches")


def _seed_file(seed: int) -> str:
    return os.path.join(FETCHES_DIR, f"{seed}.json")


def write_clean_entry(seed: int, data: dict):
    os.makedirs(FETCHES_DIR, exist_ok=True)
    n = 0
    while True:
        suffix = "" if n == 0 else f"-{n}"
        path = os.path.join(FETCHES_DIR, f"{seed}-quick{suffix}.json")
        if not os.path.exists(path):
            break
        n += 1
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def _load(seed: int) -> list:
    path = _seed_file(seed)
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    return []


def write_entry(seed: int, entry_type: str, params: dict, results: dict):
    entries = _load(seed)
    entry = {
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "type": entry_type,
        "params": params,
        "results": results,
    }
    entries.append(entry)
    path = _seed_file(seed)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(entries, f, indent=2, ensure_ascii=False)


def all_seed_files(seed: int) -> list[str]:
    files = []
    for fname in sorted(os.listdir(FETCHES_DIR)):
        if fname == f"{seed}.json" or fname.startswith(f"{seed}-extra") and fname.endswith(".json") or fname.startswith(f"{seed}-quick") and fname.endswith(".json"):
            files.append(os.path.join(FETCHES_DIR, fname))
    return files


def format_any(data) -> list[str]:
    if isinstance(data, dict):
        lines = [f"Quick scan  spawn ({data.get('spawn', {}).get('x', '?')}, {data.get('spawn', {}).get('z', '?')})"]
        ow_b = len(data.get("overworld_biomes", []))
        ow_s = len(data.get("overworld_structures", []))
        n_b = len(data.get("nether_biomes", []))
        n_s = len(data.get("nether_structures", []))
        n_f = len(data.get("nether_fortresses", []))
        e_b = len(data.get("end_biomes", []))
        e_s = len(data.get("end_structures", []))
        lines.append(f"  Overworld: {ow_b} biomes, {ow_s} structures")
        lines.append(f"  Nether:    {n_b} biomes, {n_s} structures, {n_f} fortresses")
        lines.append(f"  End:       {e_b} biomes, {e_s} structures")
        return lines
    if isinstance(data, list):
        lines = []
        for i, e in enumerate(data, 1):
            dt = e.get("timestamp", "?")
            t = e.get("type", "?")
            p = e.get("params", {})
            r = e.get("results", {})

            t_label = {
                "search_all": "Search All",
                "find_structure": "Find Structure",
                "find_biome": "Find Biome",
                "ssv": "SSV Fortress",
            }.get(t, t)

            dim = p.get("dimension", "?")
            cx, cz = p.get("cx", "?"), p.get("cz", "?")
            lines.append(f"[{i}] {dt} | {t_label} | {dim} | center ({cx}, {cz})")

            if t == "search_all":
                n_b = len(r.get("biomes", []))
                n_s = len(r.get("structures", []))
                lines.append(f"     Biomes: {n_b}  |  Structures: {n_s}")
            elif t == "find_structure":
                lines.append(f"     Structure: {p.get('structure', '?')}  |  Top: {p.get('top_n', '?')}")
            elif t == "find_biome":
                lines.append(f"     Biome: {p.get('biome', '?')}  |  Top: {p.get('top_n', '?')}")
            elif t == "ssv":
                lines.append(f"     Results: {len(r.get('fortresses', []))}")
        return lines
    return ["Unknown format."]


def format_summary(seed: int) -> list[str]:
    files = all_seed_files(seed)
    if not files:
        return ["No saved results for this seed."]

    lines = []
    for path in files:
        fname = os.path.basename(path)
        try:
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
        except Exception:
            lines.append(f"[{fname}] Could not read file.")
            continue
        sub = format_any(data)
        if sub:
            lines.append(f"[{fname}] {sub[0]}")
            lines.extend(f"   {l}" for l in sub[1:])
        else:
            lines.append(f"[{fname}] (empty)")
    return lines
