"""Standalone SQLite database for TOKO_ONLINE storefront & admin."""

import json
import os
import sqlite3
from contextlib import contextmanager
from typing import Any, Dict, Generator, List, Optional

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.getenv("TOKO_DB_PATH", "").strip() or os.path.join(BASE_DIR, "toko_online.db")

DEFAULT_SETTINGS: Dict[str, str] = {
    "store_name": "AA Group",
    "tagline": "Living & Kitchen",
    "announcement": "Gratis Ongkir Pulau Jawa untuk pembelian min. Rp 350.000 • Melayani Eceran & Grosir",
    "hero_title": "Hangatkan Rumah dengan Perabot Estetik & Fungsional",
    "hero_subtitle": "Temukan kurasi peralatan masak anti-lengket, organizer rapi, hingga dekorasi ruang tamu berkualitas premium dengan harga ramah di kantong.",
    "hero_image": "https://images.unsplash.com/photo-1556911220-bff31c812dba?auto=format&fit=crop&w=1000&q=80",
    "footer_desc": "Pusat perabotan & perlengkapan rumah tangga modern yang menggabungkan estetika hangat dan harga terjangkau.",
    "whatsapp_phone": "6281234567890",
    "address": "Jl. Mertoyudan Raya No. 88, Kab. Magelang, Jawa Tengah",
    "hours": "Senin - Minggu: 08.00 - 20.00 WIB",
}

SEED_PRODUCTS: List[Dict[str, Any]] = [
    {
        "name": "Wajan Anti Lengket Granit 28cm + Tutup Kaca",
        "category": "Dapur & Masak",
        "price": 189000,
        "original_price": 245000,
        "stock": 25,
        "unit": "pcs",
        "badge": "Terlaris",
        "image_url": "https://images.unsplash.com/photo-1584990347449-a2d4c2c044c9?auto=format&fit=crop&w=700&q=80",
        "description": "Wajan penggorengan lapisan batu granit PFOA-Free. Memasak lebih sehat dengan sedikit minyak, panas merata, dan mudah dibersihkan.",
        "specs": "Diameter: 28 cm | Material: Die-cast Aluminium + Granit | Kompor: Gas & Induksi",
    },
    {
        "name": "Set Pisau Dapur Stainless Steel 6-in-1 + Blok Kayu",
        "category": "Dapur & Masak",
        "price": 165000,
        "original_price": 210000,
        "stock": 18,
        "unit": "set",
        "badge": "Promo",
        "image_url": "https://images.unsplash.com/photo-1593618998160-e34014e67546?auto=format&fit=crop&w=700&q=80",
        "description": "Satu set lengkap pisau dapur tajam berbahan stainless steel anti karat dilengkapi blok penyimpanan kayu pinus alami.",
        "specs": "Isi: 5 Pisau + Gunting + Blok Kayu | Bilah: Stainless Steel 3Cr13",
    },
    {
        "name": "Rak Penyimpanan Dapur Serbaguna 3 Susun Roda",
        "category": "Penyimpanan & Organisasi",
        "price": 145000,
        "original_price": 180000,
        "stock": 20,
        "unit": "pcs",
        "badge": "Terlaris",
        "image_url": "https://images.unsplash.com/photo-1595428774223-ef52624120d2?auto=format&fit=crop&w=700&q=80",
        "description": "Troli rak susun kokoh dengan roda putar 360 derajat. Cocok untuk bumbu dapur, buah, atau perlengkapan kamar mandi.",
        "specs": "Dimensi: 42 x 30 x 78 cm | Material: Baja karbon powder-coating",
    },
    {
        "name": "Set Dispenser Sabun Cair Keramik Matte 350ml",
        "category": "Kamar Mandi",
        "price": 89000,
        "original_price": 115000,
        "stock": 30,
        "unit": "set",
        "badge": "Estetik",
        "image_url": "https://images.unsplash.com/photo-1584622650111-993a426fbf0a?auto=format&fit=crop&w=700&q=80",
        "description": "Botol pompa sabun keramik matte earth-tone dengan kepala pompa anti karat dan tatakan bambu alami.",
        "specs": "Kapasitas: 350 ml (2 botol) | Material: Keramik + Tatakan Bambu",
    },
    {
        "name": "Termos Vakum Minimalis Stainless 1 Liter Gagang Kayu",
        "category": "Dapur & Masak",
        "price": 135000,
        "original_price": 169000,
        "stock": 15,
        "unit": "pcs",
        "badge": "Favorit",
        "image_url": "https://images.unsplash.com/photo-1602143407151-7111542de6e8?auto=format&fit=crop&w=700&q=80",
        "description": "Teko termos vakum dinding ganda yang menjaga suhu air panas maupun dingin hingga 24 jam.",
        "specs": "Kapasitas: 1000 ml | Material: Stainless Steel SUS 316 Food Grade",
    },
    {
        "name": "Set Toples & Kotak Makan Kedap Udara (Isi 5 Pcs)",
        "category": "Penyimpanan & Organisasi",
        "price": 112000,
        "original_price": 149000,
        "stock": 40,
        "unit": "set",
        "badge": "Hemat",
        "image_url": "https://images.unsplash.com/photo-1610701596007-11502861dcfa?auto=format&fit=crop&w=700&q=80",
        "description": "Wadah penyimpanan bahan makanan kering dengan segel silikon kedap udara agar makanan tetap renyah lebih lama.",
        "specs": "Isi 5 Ukuran: 460ml (2x), 700ml (2x), 1300ml (1x) | BPA-Free",
    },
    {
        "name": "Lampu Meja Kayu Nordic Kap Kain Linen Hangat",
        "category": "Ruang Tamu",
        "price": 159000,
        "original_price": 199000,
        "stock": 12,
        "unit": "pcs",
        "badge": "Baru",
        "image_url": "https://images.unsplash.com/photo-1507473885765-e6ed057f782c?auto=format&fit=crop&w=700&q=80",
        "description": "Lampu meja nakas dan ruang tamu bergaya Japandi dengan dudukan kayu solid dan kap kain linen hangat.",
        "specs": "Tinggi: 32 cm | Fitting: E27 (Termasuk Bohlam Warm White 5W)",
    },
    {
        "name": "Keranjang Laundry Anyaman Rotan Sintetis + Tutup",
        "category": "Kamar Mandi",
        "price": 175000,
        "original_price": 220000,
        "stock": 14,
        "unit": "pcs",
        "badge": "Terlaris",
        "image_url": "https://images.unsplash.com/photo-1583847268964-b28dc8f51f92?auto=format&fit=crop&w=700&q=80",
        "description": "Keranjang pakaian kotor berkapasitas besar dari anyaman rotan sintetis tahan lembap dengan kantong furing.",
        "specs": "Kapasitas: 60 Liter (40 x 30 x 55 cm) | Anti Jamur",
    },
]


@contextmanager
def get_connection() -> Generator[sqlite3.Connection, None, None]:
    """Yield a SQLite connection with WAL mode and foreign keys enabled."""
    conn = sqlite3.connect(DB_PATH, timeout=5.0)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL;")
    conn.execute("PRAGMA busy_timeout=5000;")
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def init_db() -> None:
    """Create tables and seed default store settings and sample products if empty."""
    with get_connection() as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS settings (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL DEFAULT ''
            );

            CREATE TABLE IF NOT EXISTS products (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                category TEXT NOT NULL DEFAULT 'Umum',
                price REAL NOT NULL DEFAULT 0,
                original_price REAL NOT NULL DEFAULT 0,
                stock INTEGER NOT NULL DEFAULT 10,
                unit TEXT NOT NULL DEFAULT 'pcs',
                badge TEXT DEFAULT '',
                image_url TEXT DEFAULT '',
                description TEXT DEFAULT '',
                specs TEXT DEFAULT '',
                created_at TEXT NOT NULL DEFAULT (datetime('now', 'localtime'))
            );

            CREATE TABLE IF NOT EXISTS orders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                order_no TEXT NOT NULL UNIQUE,
                customer_name TEXT NOT NULL,
                customer_address TEXT NOT NULL,
                payment_method TEXT NOT NULL DEFAULT 'Transfer Bank',
                items_json TEXT NOT NULL DEFAULT '[]',
                total REAL NOT NULL DEFAULT 0,
                status TEXT NOT NULL DEFAULT 'Baru',
                created_at TEXT NOT NULL DEFAULT (datetime('now', 'localtime'))
            );
            """
        )

        for k, v in DEFAULT_SETTINGS.items():
            conn.execute(
                "INSERT OR IGNORE INTO settings (key, value) VALUES (?, ?)",
                (k, v),
            )

        count = conn.execute("SELECT COUNT(*) FROM products").fetchone()[0]
        if count == 0:
            for p in SEED_PRODUCTS:
                conn.execute(
                    """
                    INSERT INTO products (name, category, price, original_price, stock, unit, badge, image_url, description, specs)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        p["name"], p["category"], p["price"], p["original_price"],
                        p["stock"], p["unit"], p["badge"], p["image_url"],
                        p["description"], p["specs"],
                    ),
                )


def get_settings() -> Dict[str, str]:
    """Return store settings merged with defaults."""
    with get_connection() as conn:
        rows = conn.execute("SELECT key, value FROM settings").fetchall()
        merged = dict(DEFAULT_SETTINGS)
        for r in rows:
            merged[r["key"]] = r["value"]
        return merged


def save_settings(data: Dict[str, str]) -> Dict[str, str]:
    """Persist store settings."""
    with get_connection() as conn:
        for k in DEFAULT_SETTINGS:
            if k in data:
                conn.execute(
                    "INSERT INTO settings (key, value) VALUES (?, ?) ON CONFLICT(key) DO UPDATE SET value = excluded.value",
                    (k, str(data[k]).strip()),
                )
    return get_settings()


def list_products() -> List[Dict[str, Any]]:
    """Return all products ordered newest first."""
    with get_connection() as conn:
        rows = conn.execute("SELECT * FROM products ORDER BY id DESC").fetchall()
        return [dict(r) for r in rows]


def create_product(data: Dict[str, Any]) -> Dict[str, Any]:
    """Create a new storefront product."""
    with get_connection() as conn:
        cur = conn.execute(
            """
            INSERT INTO products (name, category, price, original_price, stock, unit, badge, image_url, description, specs)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                data["name"].strip(),
                data.get("category", "Umum").strip() or "Umum",
                max(0.0, float(data.get("price", 0) or 0)),
                max(0.0, float(data.get("original_price", 0) or 0)),
                max(0, int(data.get("stock", 0) or 0)),
                data.get("unit", "pcs").strip() or "pcs",
                data.get("badge", "").strip(),
                data.get("image_url", "").strip(),
                data.get("description", "").strip(),
                data.get("specs", "").strip(),
            ),
        )
        row = conn.execute("SELECT * FROM products WHERE id = ?", (cur.lastrowid,)).fetchone()
        return dict(row)


def update_product(product_id: int, data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    """Update an existing storefront product."""
    with get_connection() as conn:
        existing = conn.execute("SELECT * FROM products WHERE id = ?", (product_id,)).fetchone()
        if not existing:
            return None
        conn.execute(
            """
            UPDATE products
            SET name = ?, category = ?, price = ?, original_price = ?, stock = ?,
                unit = ?, badge = ?, image_url = ?, description = ?, specs = ?
            WHERE id = ?
            """,
            (
                data.get("name", existing["name"]).strip(),
                data.get("category", existing["category"]).strip() or "Umum",
                max(0.0, float(data.get("price", existing["price"]) or 0)),
                max(0.0, float(data.get("original_price", existing["original_price"]) or 0)),
                max(0, int(data.get("stock", existing["stock"]) or 0)),
                data.get("unit", existing["unit"]).strip() or "pcs",
                data.get("badge", existing["badge"]).strip(),
                data.get("image_url", existing["image_url"]).strip(),
                data.get("description", existing["description"]).strip(),
                data.get("specs", existing["specs"]).strip(),
                product_id,
            ),
        )
        row = conn.execute("SELECT * FROM products WHERE id = ?", (product_id,)).fetchone()
        return dict(row)


def delete_product(product_id: int) -> bool:
    """Delete a storefront product."""
    with get_connection() as conn:
        cur = conn.execute("DELETE FROM products WHERE id = ?", (product_id,))
        return cur.rowcount > 0


def create_order(customer_name: str, customer_address: str, payment_method: str, items: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Record a customer order using server-side product prices and deduct stock."""
    with get_connection() as conn:
        order_lines: List[Dict[str, Any]] = []
        total = 0.0
        for req_line in items:
            pid = int(req_line["product_id"])
            qty = max(1, int(req_line["qty"]))
            prod = conn.execute("SELECT * FROM products WHERE id = ?", (pid,)).fetchone()
            if not prod:
                continue
            unit_price = float(prod["price"] or 0)
            line_total = round(qty * unit_price, 2)
            total += line_total
            order_lines.append({
                "product_id": pid,
                "name": prod["name"],
                "unit": prod["unit"],
                "qty": qty,
                "unit_price": unit_price,
                "line_total": line_total,
            })
            new_stock = max(0, int(prod["stock"]) - qty)
            conn.execute("UPDATE products SET stock = ? WHERE id = ?", (new_stock, pid))

        if not order_lines:
            raise ValueError("Produk tidak ditemukan.")

        date_prefix = conn.execute("SELECT strftime('%Y%m%d', 'now', 'localtime')").fetchone()[0]
        seq = conn.execute("SELECT COUNT(*) FROM orders WHERE order_no LIKE ?", (f"ORD-{date_prefix}-%",)).fetchone()[0]
        order_no = f"ORD-{date_prefix}-{seq + 1:03d}"

        cur = conn.execute(
            """
            INSERT INTO orders (order_no, customer_name, customer_address, payment_method, items_json, total, status)
            VALUES (?, ?, ?, ?, ?, ?, 'Baru')
            """,
            (order_no, customer_name.strip(), customer_address.strip(), payment_method.strip(), json.dumps(order_lines), total),
        )
        row = dict(conn.execute("SELECT * FROM orders WHERE id = ?", (cur.lastrowid,)).fetchone())
        row["items"] = order_lines
        return row


def list_orders(limit: int = 100) -> List[Dict[str, Any]]:
    """Return recent customer orders."""
    with get_connection() as conn:
        rows = conn.execute("SELECT * FROM orders ORDER BY id DESC LIMIT ?", (limit,)).fetchall()
        res: List[Dict[str, Any]] = []
        for r in rows:
            d = dict(r)
            try:
                d["items"] = json.loads(d.get("items_json") or "[]")
            except Exception:
                d["items"] = []
            res.append(d)
        return res


def update_order_status(order_id: int, status: str) -> Optional[Dict[str, Any]]:
    """Update order status ('Baru', 'Diproses', 'Selesai')."""
    with get_connection() as conn:
        cur = conn.execute("UPDATE orders SET status = ? WHERE id = ?", (status.strip(), order_id))
        if cur.rowcount == 0:
            return None
        row = dict(conn.execute("SELECT * FROM orders WHERE id = ?", (order_id,)).fetchone())
        row["items"] = json.loads(row.get("items_json") or "[]")
        return row
