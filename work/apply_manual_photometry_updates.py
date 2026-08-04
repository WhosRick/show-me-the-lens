import json
from pathlib import Path


ROOT = Path(r"C:\Users\NANA\Desktop\Work_list\SMTL")
SYSTEMS_PATH = ROOT / "data" / "systems.json"
DATA_JS_PATH = ROOT / "assets" / "js" / "data.js"


MANUAL_UPDATES = {
    "B1608+656": {
        "image_magnitudes": [
            {"image": "A", "band": "8.4GHz", "flux_density_mjy": 34.29, "unit": "flux density (mJy)"},
            {"image": "B", "band": "8.4GHz", "flux_density_mjy": 16.79, "unit": "flux density (mJy)"},
            {"image": "C", "band": "8.4GHz", "flux_density_mjy": 17.41, "unit": "flux density (mJy)"},
            {"image": "D", "band": "8.4GHz", "flux_density_mjy": 5.88, "unit": "flux density (mJy)"},
        ],
        "image_magnitudes_summary": "8.4GHz flux density (mJy): 34.29,16.79,17.41,5.88",
        "image_magnitudes_source": "Fassnacht et al. 1999 VLA monitoring; values also tabulated in the Manchester Lens Database B1608+656 page",
        "reference": {
            "title": "The Gravitational Lens B1608+656: I. V, I, and H-Band HST Imaging",
            "roles": ["observation"],
            "note": "Surpi & Blandford; Table 1 lists the Fassnacht et al. VLA 8.4 GHz image flux densities used for the B1608+656 image-photometry entry.",
            "url": "https://ui.adsabs.harvard.edu/abs/2003ApJ...584..100S/abstract",
        },
    }
}


def merge_reference(system, ref):
    refs = system.setdefault("references", [])
    if not any(item.get("url") == ref["url"] for item in refs):
        refs.append(ref)


def main():
    systems = json.loads(SYSTEMS_PATH.read_text(encoding="utf-8"))
    for system in systems:
        update = MANUAL_UPDATES.get(system["name"])
        if not update:
            continue
        for key in ["image_magnitudes", "image_magnitudes_summary", "image_magnitudes_source"]:
            system[key] = update[key]
        merge_reference(system, update["reference"])

    SYSTEMS_PATH.write_text(json.dumps(systems, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    DATA_JS_PATH.write_text(
        "window.LENS_SYSTEMS = " + json.dumps(systems, ensure_ascii=False, indent=2) + ";\n",
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()
