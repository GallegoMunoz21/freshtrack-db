"""Construye freshtrack.db (SQLite) desde los 8 CSV de Olist/FreshTrack.

Capa "cruda" (equivalente a Bronce): sin limpieza de negocio. Solo se
asignan tipos, se convierten cadenas vacías en NULL y se pasa products a UTF-8
(el CSV original viene en latin-1).

Uso: python build_db.py [carpeta_csv] [salida.db]
"""
import sqlite3, sys, os
import pandas as pd

DATA = sys.argv[1] if len(sys.argv) > 1 else "data"
OUT = sys.argv[2] if len(sys.argv) > 2 else "freshtrack.db"

SCHEMA = """
PRAGMA foreign_keys = ON;
CREATE TABLE customers (
  customer_id TEXT PRIMARY KEY, customer_unique_id TEXT NOT NULL,
  customer_zip_code_prefix TEXT, customer_city TEXT, customer_state TEXT);
CREATE TABLE sellers (
  seller_id TEXT PRIMARY KEY, seller_zip_code_prefix TEXT,
  seller_city TEXT, seller_state TEXT);
CREATE TABLE products (
  product_id TEXT PRIMARY KEY, product_category_name TEXT,
  product_name_lenght INTEGER, product_description_lenght INTEGER,
  product_photos_qty INTEGER, product_weight_g INTEGER,
  product_length_cm INTEGER, product_height_cm INTEGER, product_width_cm INTEGER);
CREATE TABLE orders (
  order_id TEXT PRIMARY KEY,
  customer_id TEXT NOT NULL REFERENCES customers(customer_id),
  order_status TEXT, order_purchase_timestamp TEXT, order_approved_at TEXT,
  order_delivered_carrier_date TEXT, order_delivered_customer_date TEXT,
  order_estimated_delivery_date TEXT);
CREATE TABLE order_items (
  order_id TEXT NOT NULL REFERENCES orders(order_id),
  order_item_id INTEGER NOT NULL,
  product_id TEXT NOT NULL REFERENCES products(product_id),
  seller_id TEXT NOT NULL REFERENCES sellers(seller_id),
  shipping_limit_date TEXT, price REAL, freight_value REAL,
  PRIMARY KEY (order_id, order_item_id));
CREATE TABLE order_payments (
  order_id TEXT NOT NULL REFERENCES orders(order_id),
  payment_sequential INTEGER NOT NULL, payment_type TEXT,
  payment_installments INTEGER, payment_value REAL,
  PRIMARY KEY (order_id, payment_sequential));
CREATE TABLE order_reviews (
  review_id TEXT NOT NULL,
  order_id TEXT NOT NULL REFERENCES orders(order_id),
  review_score INTEGER, review_comment_title TEXT, review_comment_message TEXT,
  review_creation_date TEXT, review_answer_timestamp TEXT);
CREATE TABLE geolocation (
  geolocation_zip_code_prefix TEXT, geolocation_lat REAL, geolocation_lng REAL,
  geolocation_city TEXT, geolocation_state TEXT);
CREATE INDEX ix_orders_customer ON orders(customer_id);
CREATE INDEX ix_orders_purchase ON orders(order_purchase_timestamp);
CREATE INDEX ix_items_product ON order_items(product_id);
CREATE INDEX ix_items_seller ON order_items(seller_id);
CREATE INDEX ix_reviews_order ON order_reviews(order_id);
CREATE INDEX ix_cust_unique ON customers(customer_unique_id);
CREATE INDEX ix_cust_zip ON customers(customer_zip_code_prefix);
CREATE INDEX ix_sell_zip ON sellers(seller_zip_code_prefix);
CREATE INDEX ix_geo_zip ON geolocation(geolocation_zip_code_prefix);
"""

# tabla -> (archivo, columnas de texto que deben conservar ceros a la izquierda)
FILES = [
    ("customers", "olist_customers_dataset.csv", "utf-8"),
    ("sellers", "olist_sellers_dataset.csv", "utf-8"),
    ("products", "olist_products_dataset.csv", "latin-1"),
    ("orders", "olist_orders_dataset.csv", "utf-8"),
    ("order_items", "olist_order_items_dataset.csv", "utf-8"),
    ("order_payments", "olist_order_payments_dataset.csv", "utf-8"),
    ("order_reviews", "olist_order_reviews_dataset.csv", "utf-8"),
    ("geolocation", "olist_geolocation_dataset.csv", "utf-8"),
]

if os.path.exists(OUT):
    os.remove(OUT)
con = sqlite3.connect(OUT)
con.executescript(SCHEMA)
for table, fname, enc in FILES:
    df = pd.read_csv(os.path.join(DATA, fname), encoding=enc, dtype=str, keep_default_na=False)
    df = df.replace({"": None})
    cols = [r[1] for r in con.execute(f"PRAGMA table_info({table})")]
    df = df[cols]
    df.to_sql(table, con, if_exists="append", index=False, chunksize=50000)
    n = con.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
    print(f"{table:15s} {n:>9,d} filas")
con.commit()
bad = con.execute("PRAGMA foreign_key_check").fetchall()
print("Violaciones de llave foránea:", len(bad))
con.execute("ANALYZE")
con.commit()
con.execute("VACUUM")
con.close()
print("OK ->", OUT, f"({os.path.getsize(OUT)/1e6:.1f} MB)")
