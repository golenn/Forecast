"""Build the supporting registers at the pinned input revision (Python 3.10+)."""
import argparse
import csv
import json
import re
import subprocess
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path
from urllib.parse import quote, urlsplit, urlunsplit

BASE = "844b12c33d0b287f1f246bb52457d642f657c67b"
REMOTE = f"https://github.com/golenn/Forecast/blob/{BASE}/"
HERE = Path(__file__).resolve().parents[1]
MODULES = {
    "A1": ("02_Economics/A1_audit", ""),
    "A2": ("02_Economics/results/A2/v2.0", "A2_"),
    "B1": ("03_Technologies/results/B1/v2.0/tables", ""),
    "B2": ("03_Technologies/results/B2/v2", ""),
    "C1": ("04_Emerging_Markets/C1_Research_v2_PARTIAL", ""),
    "C2": ("04_Emerging_Markets/C2_Research_v1_PARTIAL", ""),
}
EXTERNAL = "04_External_research/report/"
KEYS = {"claims": "claim_id", "indicators": "indicator_id", "sources": "source_id",
        "drivers": "driver_id", "jokers": "joker_id", "uncertainties": "uncertainty_id",
        "links": "edge_id", "coverage": "question_id"}
C2_ALIASES = {
    "jokers": {"Событие": "event", "Claim": "signal_claim_ids", "Слабые сигналы": "signals",
               "Sources": "source_ids", "Причинная цепочка": "consequences_chain",
               "Акторы": "affected_actors", "Окно": "horizon", "Контраргументы": "counterarguments",
               "Ответ": "responses", "Условие нереализации": "limitations"},
    "uncertainties": {"Вопрос": "label", "Полюс A": "low_pole", "Полюс B": "high_pole",
                      "Drivers": "related_driver_ids", "Claims": "claim_ids",
                      "Индикатор/выборка": "leading_indicators", "Опровержение/пересмотр": "limitations"},
}
NULLS = {"", "na", "n/a", "nan", "—", "–", "-", "null"}
PRIMARY_IDS = re.compile(r"\b[A-C][12]-S\d+\b")


def normalized(text):
    return " ".join(unicodedata.normalize("NFKC", text).casefold().split())


def origin(path, start=None, end=None):
    anchor = ""
    if start:
        anchor = f"#L{start}"
        if end and end != start:
            anchor += f"-L{end}"
    return REMOTE + quote(path) + anchor


def number(text):
    text = text.strip().replace("−", "-").replace("\u00a0", "").replace(",", ".")
    return text if re.fullmatch(r"[+-]?(?:\d+(?:\.\d+)?|\.\d+)(?:[eE][+-]?\d+)?", text) else ""


def get_rows(root, path):
    with (root / path).open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        _ = reader.fieldnames
        previous = reader.line_num
        for row in reader:
            if None in row or None in row.values():
                raise ValueError(f"{path}:{reader.line_num} ragged CSV")
            yield row, previous + 1, reader.line_num
            previous = reader.line_num


def write(folder, name, rows, fields=None):
    rows = list(rows)
    if fields is None:
        fields = list(dict.fromkeys(key for row in rows for key in row))
    with (folder / name).open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def urlkey(link):
    url = urlsplit(link.strip().rstrip(".,;"))
    if url.scheme not in {"https", "http"} or not url.netloc:
        return ""
    return urlunsplit(("", url.netloc.lower().removeprefix("www."),
                       url.path.rstrip("/"), url.query, ""))


def parse_markdown(root, path):
    section = []
    for line_no, line in enumerate((root / path).read_text().splitlines(), 1):
        header = re.match(r"^(#{1,6}) (.*)", line)
        if header:
            level = len(header[1])
            section = [(i, s) for i, s in section if i < level]
            section.append((level, header[2]))
        yield line_no, " / ".join(s for _, s in section), line.strip()


def catalog_path(path):
    if path.startswith("00_"):
        return "METHOD", "course_pdf" if path.endswith(".pdf") else "protocol"
    if path.startswith("04_External"):
        if "/charts/" in path:
            return "EXT", "source_visualization"
        if path.endswith(".pptx") or path.endswith("Notes_2_Speakers.md") or "04_presentation_" in path:
            return "EXT", "presentation_derivative"
        return "EXT", "external_report"
    for module, (folder, _) in MODULES.items():
        parent = folder.removesuffix("/tables")
        if path.startswith(parent + "/"):
            if "/archive/" in path or "/original/" in path:
                return module, "archive_or_original"
            if path.endswith(".csv"):
                return module, "source_table"
            if path.endswith((".html", ".png", ".zip")):
                return module, "render_or_package"
            return module, "report_or_support"
    match = re.search(r"/([A-C][12])_", path)
    return (match[1], "specialized_task") if match else ("PROJECT", "index")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inputs", type=Path, default=HERE.parent)
    parser.add_argument("--tree-json", type=Path, help="Optional GitHub tree manifest")
    args = parser.parse_args()
    root = args.inputs.resolve()
    data = HERE / "data"
    if args.tree_json:
        tree = json.loads(args.tree_json.read_text())
    else:
        raw = subprocess.check_output(["git", "-C", str(root), "ls-tree", "-rlz", BASE])
        tree = []
        for record in raw.decode().strip("\0").split("\0"):
            header, path = record.split("\t", 1)
            _, _, sha, size = header.split()
            tree.append({"path": path, "sha": sha, "size": int(size)})
    input_files = []
    for row in sorted(tree, key=lambda x: x["path"]):
        module, role = catalog_path(row["path"])
        name = Path(row["path"]).stem
        input_files.append(dict(module=module, role=role, path=row["path"], bytes=row["size"],
                                git_blob=row["sha"], table_group=name.removeprefix("A2_") if row["path"].endswith(".csv") else "",
                                url=origin(row["path"])))
    write(data, "inventory.csv", input_files)

    alias_rows = [x for x, _, _ in get_rows(data, "equivalences.csv")]
    aliases = {}
    for row in alias_rows:
        key = (row["kind"], row["origin_id"])
        if key in aliases:
            raise ValueError(f"Duplicate equivalence {key}")
        aliases[key] = row["canonical_id"]

    by_type = defaultdict(list)
    per_module = defaultdict(dict)
    for module, (folder, prefix) in MODULES.items():
        for kind, id_key in KEYS.items():
            path = f"{folder}/{prefix}{kind}.csv"
            for record, start, end in get_rows(root, path):
                if module == "C2":
                    rename = C2_ALIASES.get(kind, {})
                    record = {rename.get(key, key): value for key, value in record.items()}
                origin_id = record[id_key]
                canonical = aliases.get((kind, origin_id), origin_id)
                enriched = {"module": module, "canonical_id": canonical,
                            **record, "origin_url": origin(path, start, end)}
                by_type[kind].append(enriched)
                if kind in {"claims", "indicators"}:
                    per_module[module].setdefault(kind, []).append(enriched)

    ext_sources = {}
    source_path = EXTERNAL + "03_sources_and_assumptions_registry.md"
    for line_no, section, line in parse_markdown(root, source_path):
        match = re.match(r"^\| \*\*\[(S\d+[a-z]?)\]\*\* \|(.+)", line)
        if not match:
            continue
        cells = [x.strip() for x in line.strip("|").split("|")]
        if len(cells) < 6:
            continue
        local_id = f"EXT-{match[1]}"
        urls = re.findall(r"https?://[^\s;|<>]+", cells[3])
        ext_sources[local_id] = ";".join(urls)
        by_type["sources"].append(dict(module="EXT", canonical_id=local_id, source_id=local_id,
                                       organization="", title=cells[1], publication_date=cells[2],
                                       url_or_doi=ext_sources[local_id], source_type=cells[4],
                                       method=cells[5], access_status="AS_REPORTED",
                                       origin_url=origin(source_path, line_no)))

    for kind in KEYS:
        known_ids = {row[KEYS[kind]] for row in by_type[kind]}
        unknown = {rid for table, rid in aliases if table == kind} - known_ids
        if unknown:
            raise ValueError(f"Unknown {kind} aliases: {sorted(unknown)}")

    source_urls = defaultdict(list)
    source_groups = defaultdict(set)
    for row in by_type["sources"]:
        for url in re.findall(r"https?://[^\s;|<>]+", row.get("url_or_doi", "")):
            key = urlkey(url)
            if key:
                source_urls[row["source_id"]].append(url)
                source_groups[key].add(row["source_id"])
    grouped = {source: sorted(set().union(*(source_groups[urlkey(url)] for url in urls)))
               for source, urls in source_urls.items()}
    for row in by_type["sources"]:
        row["same_url_source_ids"] = "|".join(grouped.get(row["source_id"], []))

    for kind in ("drivers", "jokers", "uncertainties", "links", "coverage", "sources"):
        write(data, f"{kind}.csv", by_type[kind])

    observed = defaultdict(list)
    for row in by_type["claims"]:
        for identifier in re.findall(r"\b[A-C][12]-I[A-Z]*\d+\b", row["indicator_id"]):
            observed[(row["module"], identifier)].append(row)

    for module, tables in per_module.items():
        write(data, f"claims_{module}.csv", tables["claims"])
        indicators = []
        for row in tables["indicators"]:
            backing = observed[(module, row["indicator_id"])]
            indicators.append({
                **row,
                "value_numeric": number(row["normalized_value"]),
                "claim_ids": "|".join(x["claim_id"] for x in backing),
                "claim_types": "|".join(sorted({x["claim_type"] for x in backing})),
                "source_urls": "|".join(dict.fromkeys(url for sid in PRIMARY_IDS.findall(row["source_id"])
                                                     for url in source_urls[sid])),
            })
        write(data, f"quantitative_{module}.csv", indicators)

    external = []
    for path in sorted(x["path"] for x in input_files
                       if x["path"].startswith(EXTERNAL) and x["path"].endswith(".md")):
        for line_no, section, line in parse_markdown(root, path):
            if not line or line.startswith(("---", "<!--", "> [!")):
                continue
            refs = list(dict.fromkeys(f"EXT-{sid}" for sid in re.findall(r"\b(S\d+[a-z]?)\b", line)))
            if path == source_path and re.match(r"^\| \*\*\[S\d", line):
                continue
            if line.startswith("|"):
                cells = [part.strip() for part in line.strip("|").split("|")]
                if all(re.fullmatch(r"[:\- ]+", c) for c in cells):
                    continue
                serialized = json.dumps(cells, ensure_ascii=False)
            else:
                serialized = ""
            external.append(dict(external_id=f"EXT-{Path(path).name[:2]}-{line_no:03}",
                                 section=section.split(" / ")[-1], text=line, cells_json=serialized,
                                 external_source_ids="|".join(refs),
                                 primary_urls="|".join(ext_sources.get(s, "") for s in refs if ext_sources.get(s)),
                                 status="AS_REPORTED", origin_url=origin(path, line_no)))
    write(data, "external_extract.csv", external)

    exact = defaultdict(list)
    for row in by_type["claims"]:
        key = tuple(normalized(row.get(field, "")) for field in
                    ("statement", "claim_type", "value", "lower", "upper",
                     "unit", "geography", "segment", "period"))
        exact[key].append(row)
    duplicates = []
    for group in exact.values():
        if len(group) < 2:
            continue
        for row in group:
            ids = [x["claim_id"] for x in group]
            duplicates.append(dict(claim_id=row["claim_id"], exact_group=ids[0],
                                   member_ids="|".join(ids), origin_url=row["origin_url"]))
    write(data, "exact_duplicates.csv", duplicates,
          ["claim_id", "exact_group", "member_ids", "origin_url"])
    totals = {kind: len(rows) for kind, rows in by_type.items()}
    totals.update(external_extract=len(external), inventory=len(input_files),
                  exact_duplicate_rows=len(duplicates), semantic_alias_rows=len(alias_rows),
                  coverage={module: dict(Counter(x["status"] for x in by_type["coverage"]
                                                  if x["module"] == module and re.search(r"-[QF]\d", x["question_id"])))
                            for module in MODULES})
    (data / "counts.json").write_text(json.dumps(totals, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps(totals, ensure_ascii=False))


if __name__ == "__main__":
    main()
