# Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                     E-Commerce Data Warehouse                    │
└─────────────────────────────────────────────────────────────────┘

LAYER 1: SOURCE DATA
════════════════════════════════════════════════════════════════
    CSV Files (121 MB)
    ├── olist_customers_dataset.csv (8.7 MB)
    ├── olist_orders_dataset.csv (17 MB)
    ├── olist_products_dataset.csv (2.3 MB)
    ├── olist_order_items_dataset.csv (15 MB)
    ├── olist_order_payments_dataset.csv (5.6 MB)
    ├── olist_geolocation_dataset.csv (59 MB)
    ├── olist_order_reviews_dataset.csv (14 MB)
    ├── olist_sellers_dataset.csv (171 KB)
    └── product_category_name_translation.csv (2.6 KB)


LAYER 2: INGESTION & EXTRACTION
════════════════════════════════════════════════════════════════
    ┌──────────────────────────────────────┐
    │   Python ETL (load_raw_data.py)      │
    │   - Pandas: Read CSV                  │
    │   - SQLAlchemy: Map to tables        │
    │   - Error handling & logging          │
    └──────────────────────────────────────┘
              ↓ (Batch Load)


LAYER 3: STAGING LAYER
════════════════════════════════════════════════════════════════
    PostgreSQL Database (ecommerce_dw)
    
    stg_customers          stg_orders          stg_products
    │ customer_id          │ order_id          │ product_id
    │ customer_unique_id   │ customer_id       │ product_category_name
    │ zip_code_prefix      │ order_status      │ product_name_lenght
    │ city                 │ purchase_ts       │ description_lenght
    └─ state               └─ approved_at      └─ dimensions
    (99,441 rows)          (99,441 rows)       (32,951 rows)

    stg_order_items        stg_payments
    │ order_id             │ order_id
    │ order_item_id        │ payment_type
    │ product_id           │ payment_value
    │ seller_id            │ payment_ts
    └─ price, freight      └─ installments
    (112,650 rows)         (103,886 rows)


LAYER 4: ORCHESTRATION
════════════════════════════════════════════════════════════════
    Apache Airflow
    
    ┌─────────────────┐
    │ extract_data    │
    └────────┬────────┘
             ↓
    ┌─────────────────┐
    │ load_staging    │
    └────────┬────────┘
             ↓
    ┌────────────────────────┐
    │ build_dimensions       │
    │  ├─ dim_customer       │
    │  ├─ dim_product        │
    │  └─ dim_time           │
    └────────┬───────────────┘
             ↓
    ┌─────────────────┐
    │ build_fact_sales│
    └────────┬────────┘
             ↓
    ┌──────────────────────┐
    │ run_quality_checks   │
    └──────────────────────┘


LAYER 5: TRANSFORMATION & DATA WAREHOUSE (STAR SCHEMA)
════════════════════════════════════════════════════════════════

    DIMENSION TABLES:
    ┌─────────────────────────┐
    │    dim_customer         │
    │ PK: customer_id         │
    │ - customer_unique_id    │
    │ - customer_city         │
    │ - customer_state        │
    └─────────────────────────┘
    (99,441 rows)

    ┌─────────────────────────┐      ┌─────────────────────────┐
    │    dim_product          │      │    dim_time             │
    │ PK: product_id          │      │ PK: date_id             │
    │ - category_name         │      │ - year                  │
    └─────────────────────────┘      │ - month                 │
    (32,951 rows)                     │ - day                   │
                                      │ - quarter               │
                                      └─────────────────────────┘
                                      (634 unique dates)

    FACT TABLE (CENTER):
    ┌────────────────────────────────────────────────┐
    │           fact_sales                           │
    │ PK: sales_id                                   │
    │ FK: customer_id → dim_customer                 │
    │ FK: product_id → dim_product                   │
    │ FK: order_date → dim_time                      │
    │ - order_id                                     │
    │ - quantity                                     │
    │ - revenue                                      │
    └────────────────────────────────────────────────┘
    (450,600 transactions)


LAYER 6: ANALYTICS & VISUALIZATION
════════════════════════════════════════════════════════════════
    Power BI Desktop
    
    Dashboard Pages:
    ┌──────────────────────┐
    │ 1. Executive         │ ← KPIs: Revenue, Orders, Customers
    │                      │
    │ 2. Sales Analytics   │ ← Monthly trends, Category performance
    │                      │
    │ 3. Customer          │ ← Top cities, State distribution
    │                      │
    │ 4. Product           │ ← Top products, Category mix
    └──────────────────────┘


LAYER 7: DEPLOYMENT & MONITORING
════════════════════════════════════════════════════════════════
    Docker Containers
    ├── PostgreSQL Service (Port 5432)
    └── Airflow Service (Port 8080)

    Monitoring & Alerting
    ├── Quality Checks (Daily)
    ├── Data Freshness Checks
    ├── Performance Monitoring
    └── Error Logging


DATA FLOW EXAMPLE: Order → Warehouse → Dashboard
════════════════════════════════════════════════════════════════

Raw Order Data
    ↓
CSV File (olist_orders_dataset.csv)
    ↓
Extract (Python/Pandas)
    ↓
stg_orders (Staging Table)
    ↓
dim_customer (Customer Dimension)
dim_time (Date Dimension)
dim_product (Product Dimension)
    ↓
fact_sales (Fact Table)
    ↓
Power BI Query
    ↓
Dashboard: "Total Revenue", "Orders by City"


KEY TECHNOLOGIES
════════════════════════════════════════════════════════════════
Python 3.12          Data Processing & Scripting
Pandas 3.0.3         Data Manipulation
SQLAlchemy 2.0.50    ORM & SQL Generation
PostgreSQL 16        Relational Database
Apache Airflow 2.8   Workflow Orchestration
Docker               Containerization
Power BI 2024        Business Intelligence
Git                  Version Control
```

## Dimensional Model

```
                    ┌─────────────┐
                    │  dim_time   │
                    │  (634 rows) │
                    └─────────────┘
                           │
                           │ order_date
                           │
        ┌──────────────┬────┴─────┬──────────────┐
        │              │          │              │
        │              │          │              │
    ┌───┴──────┐  ┌────┴────┐ ┌──┴──────┐   ┌───┴──────┐
    │dim_product│  │fact_sales│ │dim_cust │   │  (other) │
    │(32.9k)   │  │ (450.6k) │ │(99.4k)  │   │ dimens.  │
    └──────────┘  └──────────┘ └─────────┘   └──────────┘
        │ pk         *│*│*│*        │ pk
        │            │ │ │ │
    product_id ◄─────┘ │ │ └────► customer_id
                       │ │ quantity
                       │ │ revenue
                    order_date

Star Schema Benefits:
✓ Optimized for queries (denormalized)
✓ Easy to understand (dimensions around fact)
✓ Fast aggregations (pre-calculated)
✓ Scalable (facts grow, dimensions stable)
✓ OLAP friendly (multi-dimensional analysis)
```

---

For detailed documentation, see README.md
