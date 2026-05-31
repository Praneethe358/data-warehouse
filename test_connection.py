from sqlalchemy import create_engine

engine = create_engine(
    "postgresql://postgres:pranii88@localhost:5432/ecommerce_dw"
)

with engine.connect() as conn:
    print("Connected Successfully!")