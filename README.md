# FreshTrack DB (SQLite) — Caso Olist / UdeCat

Base de datos SQLite lista para usar, construida desde los 8 CSV del dataset Olist (e-commerce brasileño) usado en el curso *Gestión de Proyectos y Aplicaciones Prácticas de Big Data* (UdeCat). Equivale a una capa **Bronce** tipada: con llaves y relaciones, sin limpieza de negocio.

## Uso rápido
```bash
gunzip -k freshtrack.db.gz
sqlite3 freshtrack.db "select count(*) from orders;"   # 99441
```
En Colab: `import sqlite3, pandas as pd; con = sqlite3.connect("freshtrack.db")`.
Para regenerarla desde los CSV: `python build_db.py <carpeta_csv> freshtrack.db`.

## Tablas
| Tabla | Filas |
|---|---|
| customers | 99,441 |
| sellers | 3,095 |
| products | 32,951 |
| orders | 99,441 |
| order_items | 112,650 |
| order_payments | 103,886 |
| order_reviews | 99,224 |
| geolocation | 1,000,163 |

PK/FK definidas (`PRAGMA foreign_key_check` = 0 violaciones). `order_reviews` no tiene PK porque `review_id` se repite.

## Cifras de control
- Suma `price` = 13,591,643.70 · flete = 2,251,909.54 · pagos = 16,008,872.12 (BRL)
- Ticket por ítem = 120.65 · Review promedio = 4.09 · Entrega promedio = 12.56 días

## Notas
- `products` venía en latin-1; se convirtió a UTF-8.
- Se conservan los typos originales `product_name_lenght` / `product_description_lenght` (se corrigen en la capa Plata).
- Valores vacíos del CSV quedan como NULL; fechas como texto ISO.
- Dataset original: Olist, Brazilian E-Commerce Public Dataset (CC BY-NC-SA 4.0). Uso académico.
