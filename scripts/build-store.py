"""Build the existing public store.json from CMS entries. Invalid edits retain the previous catalog."""
import json
import math
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent.parent

def read(path):
    return json.loads(path.read_text(encoding="utf-8"))

def number(value):
    return type(value) in (int, float) and math.isfinite(value)

def fail(path, reason):
    raise ValueError(f"{path}: {reason}")

def entries(folder):
    result = []
    for path in (ROOT / folder).rglob("*.json"):
        row = read(path)
        if not isinstance(row, dict):
            fail(path, "expected an object")
        order = row.pop("sort", 100)
        if not number(order):
            fail(path, "sort must be numeric")
        result.append((order, str(path), path, row))
    return [(path, row) for _, _, path, row in sorted(result, key=lambda x: x[:2])]

def nonempty(row, key):
    return isinstance(row.get(key), str) and bool(row[key].strip())

def main():
    settings = read(ROOT / "settings.json")
    announcement = settings.get("announcement") or ""
    if not isinstance(announcement, str):
        fail("settings.json", "announcement must be text")
    categories, products = [], []
    ids = set()
    for path, row in entries("categories"):
        if not nonempty(row, "id") or not nonempty(row, "label"):
            fail(path, "id and label are required")
        if row["id"] in ids or row["id"] == "全部卡券":
            fail(path, "duplicate or reserved category id")
        ids.add(row["id"])
        categories.append(row)
    product_ids = set()
    for path, row in entries("products"):
        if not nonempty(row, "id") or not re.fullmatch(r"[a-zA-Z0-9_-]+", row["id"]) or row["id"] in product_ids:
            fail(path, "invalid or duplicate product id")
        product_ids.add(row["id"])
        if not nonempty(row, "name") or row.get("category") not in ids:
            fail(path, "missing name or unknown category")
        for key in ("desc", "shortLabel", "image", "status"):
            if row.get(key) is None:
                row[key] = row["name"] if key == "shortLabel" else ""
            if not isinstance(row[key], str):
                fail(path, f"{key} must be text")
        if not number(row.get("price")) or row["price"] < 0:
            fail(path, "price must be nonnegative")
        if type(row.get("stock")) is not int or row["stock"] < 0:
            fail(path, "stock must be a nonnegative integer")
        if type(row.setdefault("enabled", True)) is not bool:
            fail(path, "enabled must be boolean")
        specs = row.get("specs")
        if not isinstance(specs, list) or not specs:
            fail(path, "at least one specification is required")
        for spec in specs:
            if not isinstance(spec, dict) or not nonempty(spec, "label") or not number(spec.get("price")) or spec["price"] < 0:
                fail(path, "invalid specification")
        products.append(row)
    catalog = {"announcement": announcement, "categories": categories, "products": products}
    dest = ROOT / "store.json"
    if dest.exists() and read(dest) == catalog:
        print("Catalog unchanged")
        return
    tmp = dest.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(catalog, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    tmp.replace(dest)
    print(f"Built {len(categories)} categories and {len(products)} products")

if __name__ == "__main__":
    main()
