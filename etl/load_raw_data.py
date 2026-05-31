import pandas as pd
from sqlalchemy import create_engine

engine = create_engine(
    "postgresql://postgres:pranii88@localhost:5432/ecommerce_dw"
)

files = {
    "stg_customers": "data/raw/olist_customers_dataset.csv",
    "stg_orders": "data/raw/olist_orders_dataset.csv",
    "stg_products": "data/raw/olist_products_dataset.csv",
    "stg_order_items": "data/raw/olist_order_items_dataset.csv",
    "stg_payments": "data/raw/olist_order_payments_dataset.csv"
}

for table, file in files.items():
    print(f"Loading {table}...")
    df = pd.read_csv(file)

    df.to_sql(
        table,
        engine,
        if_exists="append",
        index=False
    )

    print(f"{table} loaded.")
