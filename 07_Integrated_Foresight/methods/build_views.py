"""Generate compact analytical views from reviewed data and the imported source registers."""
import csv
import json
import re
from collections import defaultdict
from pathlib import Path

from build_base import get_rows, number, write

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
CHECKED = {
    "K01": ("Росстат, итоговая публикация 09.08.2026", "https://www.rosstat.gov.ru/folder/313/document/288267?print=1"),
    "K12": ("Минстрой России, сводка за II квартал", "https://telegram.me/s/minstroyrf/24543"),
    "K15": ("Eurostat, isoc_eb_ai, раздел об отраслях", "https://ec.europa.eu/eurostat/statistics-explained/index.php?title=Use_of_artificial_intelligence_in_enterprises"),
    "K17": ("EUR-Lex, EPBD 2024/1275, ст. 7(2), (4) и (5)", "https://eur-lex.europa.eu/legal-content/EN/TXT/PDF/?uri=CELEX%3A02024L1275-20260524#page=15"),
    "K22": ("McKinsey, 2024, Exhibit 1 и сноска 1", "https://www.mckinsey.com/capabilities/operations/our-insights/delivering-on-construction-productivity-is-no-longer-optional"),
    "K27": ("Procore Form 10-K FY2025, Statements of Operations", "https://www.sec.gov/Archives/edgar/data/1611052/000162828026011055/pcor-20251231.htm"),
    "K30": ("Cemex Ventures, 2025 tracked deal flow", "https://www.cemexventures.com/cemex-ventures-top-50-2026/"),
    "K31": ("IMARC Group, публичное резюме оценки", "https://www.imarcgroup.com/global-construction-robots-market"),
    "K32": ("SEC-hosted S-1/A, вторичная цитата GVR", "https://www.sec.gov/Archives/edgar/data/1960355/000110465926037908/tm2525579-11_s1a.htm"),
    "K41": ("Cemex Ventures, AI Trends 2026, классификация капитала 2025", "https://www.cemexventures.com/ai-trends-2026/"),
}
for target, source in {"K03": "K01", "K13": "K12", "K23": "K22", "K28": "K27", "K29": "K27", "K39": "K22"}.items():
    CHECKED[target] = CHECKED[source]


def load(name):
    return [row for row, _, _ in get_rows(DATA, name)]


def ids(row, field):
    return [i for i in re.split(r"[;|]", row[field]) if i]


def source_labels(row, source_ids, module_sources):
    links = []
    for source_id in source_ids:
        source = module_sources.get(source_id)
        if not source:
            continue
        urls = re.findall(r"https?://[^\s;|<>]+", source["url_or_doi"])
        links.extend((source_id, url) for url in urls[:1])
    if row["id"] in CHECKED:
        links.insert(0, CHECKED[row["id"]])
    seen = set()
    for title, url in links:
        if url not in seen:
            seen.add(url)
            yield f"[{title}]({url})"


def main():
    key = {r["id"]: r for r in load("key_evidence.csv")}
    module_claims = {row["claim_id"]: row for p in sorted(DATA.glob("claims_*.csv")) for row in load(p.name)}
    ext = {row["external_id"]: row for row in load("external_extract.csv")}
    module_sources = {r["source_id"]: r for r in load("sources.csv")}
    origins = {**module_claims, **ext}

    items = defaultdict(list)
    for path in sorted(DATA.glob("quantitative_*.csv")):
        for row in load(path.name):
            items[row["canonical_id"]].append(row)
    index = []
    for canonical, group in items.items():
        row = group[0]
        if canonical in key:
            target = key[canonical]
            current = next((p for p in group if p["value_numeric"] == target["value"]), row)
        else:
            current = row
        index.append(dict(canonical_id=canonical, representative_id=current["indicator_id"],
                          metric=current["definition"], geography=current["geography"],
                          segment=current["segment"], period=current["period"],
                          value=current["normalized_value"], value_numeric=current["value_numeric"],
                          unit=current["normalized_unit"], price_base=current["price_base"],
                          claim_types=current["claim_types"],
                          member_ids="|".join(p["indicator_id"] for p in group),
                          representative_origin=current["origin_url"]))
    write(DATA, "observation_index.csv", index)

    with (ROOT / "evidence_index.md").open("w", encoding="utf-8") as file:
        file.write("# Источники к опорным утверждениям\n\n")
        file.write("Статус и область применения каждого числа приведены в [опорной таблице](data/key_evidence.csv). "
                   "Модульные ID ведут к записи авторов, а прямые ссылки — к документу. "
                   "Для модульных записей просмотр первоисточника на этом этапе отдельно указывает PRIMARY_MATCH.\n\n")
        file.write("| ID | Утверждение | Исходные записи | Документ |\n|---|---|---|---|\n")
        for identifier, row in key.items():
            origin_ids = ids(row, "origin_ids")
            if any(name not in origins for name in origin_ids):
                raise ValueError(f"{identifier} has missing origins")
            trace = " · ".join(f"[{name}]({origins[name]['origin_url']})" for name in origin_ids)
            source_ids = list(ids(row, "external_source_ids"))
            for name in origin_ids:
                if name in module_claims:
                    source_ids.extend(ids(origins[name], "source_ids"))
            docs = " · ".join(source_labels(row, list(dict.fromkeys(source_ids)), module_sources))
            file.write(f"| {identifier} | {row['synthesis'].replace('|', '/')} | {trace} | {docs or 'Расчет / см. запись'} |\n")

    plots = [
        ("V01", ("K02", "K01")), ("V02", ("K12", "K13", "K15")),
        ("V03", ("K33", "K34", "K42", "K43")), ("V06", ("K27", "K28", "K37", "K38")),
        ("V09", ("K26",)), ("V10", ("K19", "K20", "K21", "K44")),
    ]
    write(DATA, "plot_inputs.csv", (dict(visual=plot, key_id=rid, **{k: key[rid][k] for k in
                                          ("domain", "type", "scope", "period", "value", "unit", "review", "limit")})
                                   for plot, key_ids in plots for rid in key_ids))

    external_numeric = []

    def external_record(ident, group, entity, metric, value, unit, status, horizon):
        external_numeric.append(dict(external_id=ident, group=group, entity=entity, metric=metric,
                                     reported=value, value_numeric=number(value.rstrip("%")),
                                     unit=unit, horizon=horizon, status=status,
                                     origin_url=ext[ident]["origin_url"]))

    def cells(ident):
        return [v.replace("*", "").strip() for v in json.loads(ext[ident]["cells_json"])]

    for n in range(33, 45):
        ident = f"EXT-02-{n:03}"
        columns = cells(ident)
        for col, metric in enumerate(("impact", "maturity", "speed", "uncertainty", "evidence"), 4):
            external_record(ident, "trend", columns[0], metric, columns[col], "score 1–10",
                            "EXPERT_SCORE", columns[3])
    for n in range(105, 112):
        ident = f"EXT-02-{n:03}"
        columns = cells(ident)
        for col, metric in enumerate(("signed_impact", "cascade_speed", "preparedness"), 3):
            external_record(ident, "joker", columns[0], metric, columns[col],
                            "score −10…+10" if col == 3 else "score 1–10", "HYPOTHETICAL_SCORE", "to 2040")
    for n in range(125, 134):
        ident = f"EXT-02-{n:03}"
        columns = cells(ident)
        labels = (("published_size", "USD bn", "OPAQUE_ESTIMATE", "2025–26"),
                  ("published_cagr", "% per year", "OPAQUE_FORECAST", "2025–35"),
                  ("maturity", "score 1–10", "EXPERT_SCORE", "2025–26"),
                  ("attractiveness", "score 1–10", "EXPERT_SCORE", "2025–26"),
                  ("value_pool", "score 1–10", "EXPERT_SCORE", "2025–26"),
                  ("ru_potential", "score 1–10", "EXPERT_SCORE", "2025–26"))
        for col, (metric, unit, status, horizon) in enumerate(labels, 2):
            external_record(ident, "market", columns[0], metric, columns[col], unit, status, horizon)
    for n in range(478, 483):
        ident = f"EXT-01-{n:03}"
        if ident not in ext or not ext[ident]["cells_json"]:
            continue
        columns = cells(ident)
        if len(columns) != 5:
            continue
        for position, val in enumerate(columns[1:], 1):
            external_record(ident, "scenario", f"EXT-SC{position}", columns[0], val,
                            "per source metric", "ILLUSTRATIVE_CORRIDOR", "2040")
    write(DATA, "external_numeric.csv", external_numeric)
    print(f"{len(index)} observations, {len(external_numeric)} external numeric inputs, {len(key)} key claims")


if __name__ == "__main__":
    main()
