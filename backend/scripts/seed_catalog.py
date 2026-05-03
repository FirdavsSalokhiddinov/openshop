#!/usr/bin/env python3
from __future__ import annotations

import json
import re
import sqlite3
import urllib.request
from pathlib import Path
from urllib.parse import urlparse


BASE_DIR = Path(__file__).resolve().parents[1]
DB_PATH = BASE_DIR / "db.sqlite3"
MEDIA_DIR = BASE_DIR / "media" / "products"
API_URL = (
    "https://dummyjson.com/products"
    "?limit=0&select=title,description,price,brand,category,images,thumbnail,stock"
)
USER_AGENT = "Mozilla/5.0"

SELECTED_PRODUCT_IDS = [
    123,
    160,
    78,
    133,
    126,
    101,
    81,
    161,
    106,
    121,
    122,
    124,
    125,
    127,
    128,
    129,
    130,
    131,
    132,
    159,
    79,
    80,
    82,
    100,
    105,
]

BRAND_CATEGORY_MAP = {
    "Apple": "mobile",
    "Samsung": "tablet",
    "Oppo": "mobile",
    "Realme": "mobile",
    "Asus": "laptop",
    "Huawei": "laptop",
    "Lenovo": "laptop",
    "Dell": "laptop",
}

CATEGORY_FALLBACK_MAP = {
    "smartphones": "mobile",
    "tablets": "tablet",
    "laptops": "laptop",
    "mobile-accessories": "accessory",
}


def api_request(url: str) -> bytes:
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(request) as response:
        return response.read()


def fetch_selected_products() -> list[dict]:
    payload = json.loads(api_request(API_URL))
    products_by_id = {product["id"]: product for product in payload["products"]}
    return [products_by_id[product_id] for product_id in SELECTED_PRODUCT_IDS]


def slugify(value: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-")


def file_extension(url: str) -> str:
    path = urlparse(url).path
    suffix = Path(path).suffix.lower()
    return suffix or ".jpg"


def download_image(url: str, destination: Path) -> None:
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_bytes(api_request(url))


def build_description(product: dict) -> str:
    category_label = product["category"].replace("-", " ")
    return (
        f"{product['description'].rstrip('.')}, "
        f"Brand: {product['brand']}, "
        f"Category: {category_label.title()}, "
        f"Price: ${product['price']}, "
        f"Stock available: {product['stock']} units"
    )


def manufacturer_category(product: dict) -> str:
    return BRAND_CATEGORY_MAP.get(
        product["brand"],
        CATEGORY_FALLBACK_MAP.get(product["category"], "mobile"),
    )


def ensure_manufacturer(cursor: sqlite3.Cursor, name: str, category: str) -> int:
    existing = cursor.execute(
        "SELECT id FROM product_manufacturer WHERE name = ?",
        (name,),
    ).fetchone()
    if existing:
        cursor.execute(
            "UPDATE product_manufacturer SET category = ? WHERE id = ?",
            (category, existing[0]),
        )
        return existing[0]

    cursor.execute(
        "INSERT INTO product_manufacturer (name, category) VALUES (?, ?)",
        (name, category),
    )
    return int(cursor.lastrowid)


def upsert_product(
    cursor: sqlite3.Cursor,
    *,
    name: str,
    description: str,
    manufacturer_id: int,
    price: float,
    stock: int,
    image_paths: list[str],
) -> None:
    existing = cursor.execute(
        "SELECT id FROM product_product WHERE name = ?",
        (name,),
    ).fetchone()

    image_values = image_paths + [None] * (4 - len(image_paths))
    params = (
        description,
        manufacturer_id,
        price,
        stock,
        image_values[0],
        image_values[1],
        image_values[2],
        image_values[3],
        name,
    )

    if existing:
        cursor.execute(
            """
            UPDATE product_product
            SET description = ?,
                manufacturer_id = ?,
                price = ?,
                stock = ?,
                image_src = ?,
                image_src1 = ?,
                image_src2 = ?,
                image_src3 = ?
            WHERE name = ?
            """,
            params,
        )
        return

    cursor.execute(
        """
        INSERT INTO product_product (
            name,
            description,
            manufacturer_id,
            price,
            stock,
            image_src,
            image_src1,
            image_src2,
            image_src3
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            name,
            description,
            manufacturer_id,
            price,
            stock,
            image_values[0],
            image_values[1],
            image_values[2],
            image_values[3],
        ),
    )


def save_product_images(product: dict) -> list[str]:
    unique_urls = []
    for url in [*product.get("images", []), product.get("thumbnail")]:
        if url and url not in unique_urls:
            unique_urls.append(url)

    stored_paths = []
    base_name = f"{product['id']:03d}-{slugify(product['title'])}"
    for index, url in enumerate(unique_urls[:4], start=1):
        extension = file_extension(url)
        filename = f"{base_name}-{index}{extension}"
        destination = MEDIA_DIR / filename
        download_image(url, destination)
        stored_paths.append(f"products/{filename}")

    return stored_paths


def seed() -> None:
    selected_products = fetch_selected_products()
    connection = sqlite3.connect(DB_PATH)
    cursor = connection.cursor()

    created_manufacturers = set()
    for product in selected_products:
        manufacturer_name = product["brand"]
        category = manufacturer_category(product)
        manufacturer_id = ensure_manufacturer(cursor, manufacturer_name, category)
        created_manufacturers.add(manufacturer_name)

        image_paths = save_product_images(product)
        upsert_product(
            cursor,
            name=product["title"],
            description=build_description(product),
            manufacturer_id=manufacturer_id,
            price=product["price"],
            stock=product["stock"],
            image_paths=image_paths,
        )

    connection.commit()

    manufacturer_count = cursor.execute(
        "SELECT COUNT(*) FROM product_manufacturer"
    ).fetchone()[0]
    product_count = cursor.execute(
        "SELECT COUNT(*) FROM product_product"
    ).fetchone()[0]
    connection.close()

    print(
        f"Seed complete: {product_count} products, "
        f"{manufacturer_count} manufacturers, "
        f"{len(selected_products)} imagesets refreshed."
    )


if __name__ == "__main__":
    seed()
