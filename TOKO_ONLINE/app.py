"""FastAPI backend for the standalone TOKO_ONLINE storefront & admin panel."""

import hmac
import os
import time
from typing import Any, Dict, List

from fastapi import Depends, FastAPI, File, Header, HTTPException, Request, UploadFile
from fastapi.responses import FileResponse, PlainTextResponse, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

import database as db

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
STATIC_DIR = os.path.join(BASE_DIR, "static")
UPLOADS_DIR = os.path.join(STATIC_DIR, "uploads")
ENV_PATH = os.path.join(BASE_DIR, ".env")


def _load_admin_pin() -> str:
    env_val = os.getenv("TOKO_ADMIN_PIN", "").strip()
    if env_val:
        return env_val
    if os.path.exists(ENV_PATH):
        with open(ENV_PATH, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith("#") and "=" in line:
                    k, v = line.split("=", 1)
                    if k.strip() == "TOKO_ADMIN_PIN":
                        return v.strip().strip('"').strip("'")
    return ""


def require_admin(x_toko_pin: str = Header(default="")) -> None:
    """Validate Admin PIN for managing store settings, products, and orders."""
    expected = _load_admin_pin()
    if not expected:
        return
    if not x_toko_pin or not hmac.compare_digest(x_toko_pin.strip(), expected):
        raise HTTPException(status_code=401, detail="PIN Admin salah.")


app = FastAPI(title="Toko Online Griyahome", version="1.0.0")


class PinPayload(BaseModel):
    pin: str = Field(default="")


class SettingsPayload(BaseModel):
    store_name: str = Field(..., min_length=1, max_length=100)
    tagline: str = Field(default="Living & Kitchen", max_length=80)
    announcement: str = Field(default="", max_length=250)
    hero_title: str = Field(default="", max_length=200)
    hero_subtitle: str = Field(default="", max_length=400)
    hero_image: str = Field(default="", max_length=500)
    footer_desc: str = Field(default="", max_length=400)
    whatsapp_phone: str = Field(default="6281234567890", max_length=30)
    address: str = Field(default="", max_length=250)
    hours: str = Field(default="", max_length=120)


class ProductPayload(BaseModel):
    name: str = Field(..., min_length=1, max_length=150)
    category: str = Field(default="Umum", max_length=60)
    price: float = Field(default=0.0, ge=0)
    original_price: float = Field(default=0.0, ge=0)
    stock: int = Field(default=10, ge=0)
    unit: str = Field(default="pcs", max_length=30)
    badge: str = Field(default="", max_length=30)
    image_url: str = Field(default="", max_length=500)
    description: str = Field(default="", max_length=500)
    specs: str = Field(default="", max_length=500)


class OrderLinePayload(BaseModel):
    product_id: int
    qty: int = Field(default=1, ge=1)


class OrderPayload(BaseModel):
    customer_name: str = Field(..., min_length=1, max_length=80)
    customer_address: str = Field(..., min_length=1, max_length=250)
    payment_method: str = Field(default="Transfer Bank", max_length=80)
    items: List[OrderLinePayload] = Field(..., min_length=1)


class OrderStatusPayload(BaseModel):
    status: str = Field(..., min_length=1, max_length=30)


@app.on_event("startup")
def startup_event() -> None:
    """Initialize standalone storefront SQLite database on startup."""
    os.makedirs(UPLOADS_DIR, exist_ok=True)
    db_dir = os.path.dirname(os.path.abspath(db.DB_PATH))
    if db_dir:
        os.makedirs(db_dir, exist_ok=True)
    db.init_db()


if os.path.isdir(STATIC_DIR):
    app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


@app.get("/")
def serve_storefront() -> FileResponse:
    """Serve the public storefront."""
    return FileResponse(os.path.join(STATIC_DIR, "index.html"))


@app.get("/admin")
def serve_admin() -> FileResponse:
    """Serve the store owner management panel."""
    return FileResponse(os.path.join(STATIC_DIR, "admin.html"))


@app.get("/robots.txt", response_class=PlainTextResponse)
def serve_robots(request: Request) -> str:
    """Allow search engines to index the public storefront while blocking admin routes."""
    base = str(request.base_url).rstrip("/")
    return f"User-agent: *\nAllow: /\nDisallow: /admin\nDisallow: /api/\nSitemap: {base}/sitemap.xml\n"


@app.get("/sitemap.xml")
def serve_sitemap(request: Request) -> Response:
    """Generate dynamic XML sitemap for Google Search Console indexing."""
    base = str(request.base_url).rstrip("/")
    xml = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        f'  <url><loc>{base}/</loc><changefreq>daily</changefreq><priority>1.0</priority></url>\n'
        '</urlset>\n'
    )
    return Response(content=xml, media_type="application/xml")


@app.get("/api/public/store")
def api_public_store() -> Dict[str, Any]:
    """Return store settings and all products for public visitors."""
    products = db.list_products()
    categories = sorted({p["category"] for p in products if p.get("category")})
    return {
        "settings": db.get_settings(),
        "categories": categories,
        "products": products,
    }


@app.post("/api/public/orders")
def api_create_public_order(payload: OrderPayload) -> Dict[str, Any]:
    """Record a public customer order using server-side product prices."""
    try:
        order = db.create_order(
            payload.customer_name,
            payload.customer_address,
            payload.payment_method,
            [i.model_dump() for i in payload.items],
        )
        return {"order": order}
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@app.post("/api/admin/verify")
def api_verify_admin(payload: PinPayload) -> Dict[str, bool]:
    """Verify store admin PIN."""
    expected = _load_admin_pin()
    if expected and not hmac.compare_digest(payload.pin.strip(), expected):
        raise HTTPException(status_code=401, detail="PIN Admin salah.")
    return {"authenticated": True}


@app.get("/api/admin/settings", dependencies=[Depends(require_admin)])
def api_get_admin_settings() -> Dict[str, str]:
    return db.get_settings()


@app.post("/api/admin/settings", dependencies=[Depends(require_admin)])
def api_save_admin_settings(payload: SettingsPayload) -> Dict[str, str]:
    return db.save_settings(payload.model_dump())


@app.post("/api/admin/upload-image", dependencies=[Depends(require_admin)])
async def api_admin_upload_image(file: UploadFile = File(...)) -> Dict[str, str]:
    """Upload a product or banner image into static/uploads/."""
    ext = os.path.splitext(file.filename or "")[1].lower()
    if ext not in (".jpg", ".jpeg", ".png", ".webp"):
        raise HTTPException(status_code=400, detail="Format gambar harus .jpg, .png, atau .webp")
    content = await file.read()
    if not content:
        raise HTTPException(status_code=400, detail="File gambar kosong.")
    os.makedirs(UPLOADS_DIR, exist_ok=True)
    fname = f"toko_{int(time.time() * 1000)}{ext}"
    with open(os.path.join(UPLOADS_DIR, fname), "wb") as f:
        f.write(content)
    return {"url": f"/static/uploads/{fname}"}


@app.post("/api/admin/change-pin", dependencies=[Depends(require_admin)])
def api_admin_change_pin(payload: PinPayload) -> Dict[str, bool]:
    """Update TOKO_ADMIN_PIN in local .env."""
    new_pin = payload.pin.strip()
    if len(new_pin) < 4:
        raise HTTPException(status_code=400, detail="PIN baru minimal 4 karakter.")
    os.environ["TOKO_ADMIN_PIN"] = new_pin
    with open(ENV_PATH, "w", encoding="utf-8") as f:
        f.write(f"TOKO_ADMIN_PIN={new_pin}\n")
    return {"updated": True}


@app.get("/api/admin/products", dependencies=[Depends(require_admin)])
def api_admin_list_products() -> Dict[str, Any]:
    return {"products": db.list_products()}


@app.post("/api/admin/products", dependencies=[Depends(require_admin)])
def api_admin_create_product(payload: ProductPayload) -> Dict[str, Any]:
    return {"product": db.create_product(payload.model_dump())}


@app.put("/api/admin/products/{product_id}", dependencies=[Depends(require_admin)])
def api_admin_update_product(product_id: int, payload: ProductPayload) -> Dict[str, Any]:
    prod = db.update_product(product_id, payload.model_dump())
    if not prod:
        raise HTTPException(status_code=404, detail="Produk tidak ditemukan.")
    return {"product": prod}


@app.delete("/api/admin/products/{product_id}", dependencies=[Depends(require_admin)])
def api_admin_delete_product(product_id: int) -> Dict[str, bool]:
    if not db.delete_product(product_id):
        raise HTTPException(status_code=404, detail="Produk tidak ditemukan.")
    return {"deleted": True}


@app.get("/api/admin/orders", dependencies=[Depends(require_admin)])
def api_admin_list_orders() -> Dict[str, Any]:
    return {"orders": db.list_orders()}


@app.post("/api/admin/orders/{order_id}/status", dependencies=[Depends(require_admin)])
def api_admin_update_order_status(order_id: int, payload: OrderStatusPayload) -> Dict[str, Any]:
    order = db.update_order_status(order_id, payload.status)
    if not order:
        raise HTTPException(status_code=404, detail="Pesanan tidak ditemukan.")
    return {"order": order}
