import json
import re
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from urllib.parse import urlparse

import requests
from bs4 import BeautifulSoup


ROOT = Path(r"C:\Users\NANA\Desktop\Work_list\SMTL")
SYSTEMS_PATH = ROOT / "data" / "systems.json"
DATA_JS_PATH = ROOT / "assets" / "js" / "data.js"
CASTLES_REFS_URL = "https://lweb.cfa.harvard.edu/castles/refs.html"

IMAGE_LABEL_RE = re.compile(r"^(?:[A-F](?:\d)?|L\d+)$", re.I)
BAND_RE = re.compile(
    r"^(?:F\d{3,4}[A-Z]?|[UBVRIJHK]|Ks|Kp|Lp|NICMOS|WFPC2|ACS|WFC3)$", re.I
)
MAG_RE = re.compile(r"^([+-]?\d+(?:\.\d+)?)(?:\s*[±+/-]+\s*([0-9.]+))?$")
BIBCODE_RE = re.compile(r"([12]\d{3}[A-Za-z&.]{3,8}[\w.]{6,20})")


def fetch(url, timeout=30, attempts=4):
    last_error = None
    for attempt in range(attempts):
        try:
            response = requests.get(
                url,
                timeout=timeout,
                headers={"User-Agent": "show-me-the-lens data updater"},
            )
            response.raise_for_status()
            return response.text
        except requests.RequestException as exc:
            last_error = exc
            time.sleep(1.5 * (attempt + 1))
    raise last_error


def clean_text(value):
    return " ".join((value or "").replace("\xa0", " ").split())


def normal_key(value):
    return re.sub(r"[^A-Za-z0-9]", "", value or "").upper()


def individual_key(url):
    stem = Path(urlparse(url).path).stem
    return normal_key(stem)


def is_image_label(value):
    value = clean_text(value)
    return bool(IMAGE_LABEL_RE.match(value))


def is_band(value):
    value = clean_text(value)
    return bool(BAND_RE.match(value))


def parse_mag(value):
    value = clean_text(value)
    if not value:
        return None
    value = value.replace("+/-", "±").replace("+-", "±")
    match = MAG_RE.match(value)
    if not match:
        return None
    item = {"mag": float(match.group(1))}
    if match.group(2):
        item["err"] = float(match.group(2))
    return item


def parse_photometry(url):
    soup = BeautifulSoup(fetch(url, timeout=20, attempts=3), "html.parser")
    table = soup.find("table")
    if not table:
        return []

    rows = []
    for tr in table.find_all("tr"):
        cells = [clean_text(cell.get_text(" ", strip=True)) for cell in tr.find_all(["th", "td"])]
        if cells:
            rows.append(cells)

    header = []
    for cells in rows:
        if cells and cells[0].lower() == "observations":
            for cell in cells[1:]:
                if cell.lower() in {"position", "fluxes"}:
                    break
                header.append(cell)
            break
    images = [label for label in header if is_image_label(label)]
    if not images:
        return []

    items = []
    for cells in rows:
        if not cells:
            continue
        start = 0
        if cells[0].lower() == "fluxes":
            start = 1
        if start >= len(cells) or not is_band(cells[start]):
            continue
        band = cells[start]
        values = cells[start + 1 : start + 1 + len(header)]
        for label, value in zip(header, values):
            if not is_image_label(label):
                continue
            mag = parse_mag(value)
            if not mag:
                continue
            record = {"image": label, "band": band, "mag": mag["mag"]}
            if "err" in mag:
                record["err"] = mag["err"]
            items.append(record)

    # CASTLES sometimes includes a flattened summary row and the actual per-band
    # rows. Keep only the unique records.
    unique = {}
    for item in items:
        key = (item["image"], item["band"], item["mag"], item.get("err"))
        unique[key] = item
    return list(unique.values())


def preferred_summary(items):
    if not items:
        return ""
    preferred = ["F160W", "F814W", "F555W", "F606W", "F475X", "F791W", "I", "R", "V"]
    bands = {}
    for item in items:
        bands.setdefault(item["band"], []).append(item)
    selected_band = next((band for band in preferred if band in bands), sorted(bands)[0])
    ordered = sorted(
        bands[selected_band],
        key=lambda item: (re.sub(r"\d+", "", item["image"]), int(re.sub(r"\D+", "", item["image"]) or 0)),
    )
    values = [f'{item["image"]}={item["mag"]:g}' for item in ordered]
    return f"{selected_band}: " + ", ".join(values)


def role_from_title(title):
    lower = title.lower()
    roles = []
    if any(word in lower for word in ["discovery", "discover", "candidate", "new gravitational lens"]):
        roles.append("first")
    if any(word in lower for word in ["model", "mass", "hubble constant", "time delay", "time-delay"]):
        roles.append("modelling")
    if any(word in lower for word in ["hst", "nicmos", "wfpc2", "acs", "wfc3", "keck", "vla", "vlbi", "spectroscop", "photometric", "monitoring", "observation"]):
        roles.append("observation")
    if any(word in lower for word in ["follow", "monitoring", "variability", "spectroscop"]):
        roles.append("followup")
    return roles or ["observation"]


def ads_abstract_url(bibcode, href):
    if bibcode:
        return f"https://ui.adsabs.harvard.edu/abs/{bibcode}/abstract"
    if href:
        match = BIBCODE_RE.search(href)
        if match:
            return f"https://ui.adsabs.harvard.edu/abs/{match.group(1)}/abstract"
    return href


def parse_castles_refs():
    soup = BeautifulSoup(fetch(CASTLES_REFS_URL, timeout=60, attempts=5), "html.parser")
    refs_by_anchor = {}
    for anchor in soup.find_all("a"):
        name = anchor.get("name")
        if not name:
            continue
        key = normal_key(name)
        table = anchor.find_next("table")
        if not table:
            continue
        refs = []
        for tr in table.find_all("tr"):
            cells = [clean_text(cell.get_text(" ", strip=True)) for cell in tr.find_all(["th", "td"])]
            if len(cells) < 3 or cells[0].lower() == "reference":
                continue
            bibcode, authors, title = cells[0], cells[1], cells[2]
            if not title or title == "-":
                continue
            hrefs = [a.get("href") for a in tr.find_all("a") if a.get("href")]
            url = ads_abstract_url(bibcode, hrefs[0] if hrefs else "")
            refs.append(
                {
                    "title": title,
                    "roles": role_from_title(title),
                    "note": f"{authors}; CASTLES reference list; ADS abstract",
                    "url": url,
                }
            )
        if refs:
            refs_by_anchor[key] = refs
    return refs_by_anchor


def match_refs(refs_by_anchor, key):
    if key in refs_by_anchor:
        return refs_by_anchor[key]
    candidates = [
        (anchor, refs)
        for anchor, refs in refs_by_anchor.items()
        if key.startswith(anchor) or anchor.startswith(key)
    ]
    if not candidates:
        return []
    candidates.sort(key=lambda item: len(item[0]), reverse=True)
    return candidates[0][1]


def merge_refs(existing, additions, limit=10):
    refs = list(existing or [])
    seen = {ref.get("url") for ref in refs if ref.get("url")}
    added = 0
    for ref in additions:
        if ref.get("url") in seen:
            continue
        refs.append(ref)
        seen.add(ref.get("url"))
        added += 1
        if added >= limit:
            break
    return refs, added


def write_data_js(systems):
    DATA_JS_PATH.write_text(
        "window.LENS_SYSTEMS = "
        + json.dumps(systems, ensure_ascii=False, indent=2)
        + ";\n",
        encoding="utf-8",
    )


def main():
    systems = json.loads(SYSTEMS_PATH.read_text(encoding="utf-8"))
    refs_by_anchor = parse_castles_refs()
    photometry_count = 0
    ref_count = 0
    failures = []
    photometry_by_id = {}

    targets = [system for system in systems if system.get("castles_url")]
    with ThreadPoolExecutor(max_workers=12) as pool:
        futures = {
            pool.submit(parse_photometry, system["castles_url"]): system
            for system in targets
        }
        for future in as_completed(futures):
            system = futures[future]
            try:
                photometry_by_id[system["id"]] = future.result()
            except Exception as exc:
                failures.append((system.get("name", system["id"]), str(exc)))
                photometry_by_id[system["id"]] = []

    for system in systems:
        castles_url = system.get("castles_url")
        if not castles_url:
            continue
        key = individual_key(castles_url)
        photometry = photometry_by_id.get(system["id"], [])
        if photometry:
            system["image_magnitudes"] = photometry
            system["image_magnitudes_summary"] = preferred_summary(photometry)
            system["image_magnitudes_source"] = castles_url
            photometry_count += 1

        additions = match_refs(refs_by_anchor, key)
        refs, added = merge_refs(system.get("references"), additions)
        if added:
            system["references"] = refs
            ref_count += added

    SYSTEMS_PATH.write_text(json.dumps(systems, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    write_data_js(systems)
    print(f"systems={len(systems)}")
    print(f"systems_with_castles_photometry={photometry_count}")
    print(f"castles_references_added={ref_count}")
    if failures:
        print("photometry_failures:")
        for name, err in failures[:20]:
            print(f"  {name}: {err}")


if __name__ == "__main__":
    main()
