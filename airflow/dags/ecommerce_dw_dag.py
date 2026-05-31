from datetime import datetime, timedelta
from airflow import DAG
from airflow.operators.python import PythonOperator
from airflow.operators.bash import BashOperator
from airflow.providers.postgres.operators.postgres import PostgresOperator
import pandas as pd
from sqlalchemy import create_engine
import logging

logger = logging.getLogger(__name__)

# Default arguments for all operators
default_args = {
    'owner': 'data-engineer',
    'retries': 2,
    'retry_delay': timedelta(minutes=5),
    'start_date': datetime(2026, 5, 31),
    'email_on_failure': False,
}

# Define the DAG
dag = DAG(
    'ecommerce_data_warehouse',
    default_args=default_args,
    description='E-commerce Data Warehouse ETL Pipeline',
    schedule_interval='@daily',
    catchup=False,
    tags=['data-warehouse', 'ecommerce'],
)

# Database connection details
DB_HOST = 'localhost'
DB_USER = 'postgres'
DB_PASSWORD = 'pranii88'
DB_NAME = 'ecommerce_dw'
DB_PORT = 5432

# Task 1: Extract Data
def extract_data():
    """Extract data from CSV files"""
    logger.info("Starting data extraction...")
    csv_files = {
        'customers': 'data/raw/olist_customers_dataset.csv',
        'orders': 'data/raw/olist_orders_dataset.csv',
        'products': 'data/raw/olist_products_dataset.csv',
        'order_items': 'data/raw/olist_order_items_dataset.csv',
        'payments': 'data/raw/olist_order_payments_dataset.csv'
    }
    
    for name, filepath in csv_files.items():
        try:
            df = pd.read_csv(filepath)
            logger.info(f"✓ Extracted {name}: {len(df)} rows")
        except Exception as e:
            logger.error(f"✗ Failed to extract {name}: {str(e)}")
            raise
    
    logger.info("✓ Data extraction complete")

# Task 2: Load to Staging
def load_staging():
    """Load extracted data into staging tables"""
    logger.info("Starting staging data load...")
    
    engine = create_engine(
        f'postgresql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}'
    )
    
    files = {
        'stg_customers': 'data/raw/olist_customers_dataset.csv',
        'stg_orders': 'data/raw/olist_orders_dataset.csv',
        'stg_products': 'data/raw/olist_products_dataset.csv',
        'stg_order_items': 'data/raw/olist_order_items_dataset.csv',
        'stg_payments': 'data/raw/olist_order_payments_dataset.csv'
    }
    
    for table, filepath in files.items():
        try:
            df = pd.read_csv(filepath)
            df.to_sql(table, engine, if_exists='replace', index=False)
            logger.info(f"✓ Loaded to {table}: {len(df)} rows")
        except Exception as e:
            logger.error(f"✗ Failed to load {table}: {str(e)}")
            raise
    
    logger.info("✓ Staging load complete")

# Task 3: Build Dimensions
def build_dimensions():
    """Populate dimension tables"""
    logger.info("Building dimension tables...")
    
    engine = create_engine(
        f'postgresql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}'
    )
    
    with engine.connect() as conn:
        try:
            # Dim Customer
            conn.execute("""
                TRUNCATE dim_customer CASCADE;
                INSERT INTO dim_customer
                SELECT DISTINCT
                    customer_id,
                    customer_unique_id,
                    customer_city,
                    customer_state
                FROM stg_customers;
            """)
            result = conn.execute("SELECT COUNT(*) FROM dim_customer")
            logger.info(f"✓ dim_customer: {result.scalar()} rows")
            
            # Dim Product
            conn.execute("""
                TRUNCATE dim_product CASCADE;
                INSERT INTO dim_product
                SELECT DISTINCT
                    product_id,
                    product_category_name
                FROM stg_products;
            """)
            result = conn.execute("SELECT COUNT(*) FROM dim_product")
            logger.info(f"✓ dim_product: {result.scalar()} rows")
            
            # Dim Time
            conn.execute("""
                TRUNCATE dim_time CASCADE;
                INSERT INTO dim_time
                SELECT DISTINCT
                    DATE(order_purchase_timestamp),
                    EXTRACT(YEAR FROM order_purchase_timestamp)::INT,
                    EXTRACT(MONTH FROM order_purchase_timestamp)::INT,
                    EXTRACT(DAY FROM order_purchase_timestamp)::INT,
                    EXTRACT(QUARTER FROM order_purchase_timestamp)::INT
                FROM stg_orders
                WHERE order_purchase_timestamp IS NOT NULL;
            """)
            result = conn.execute("SELECT COUNT(*) FROM dim_time")
            logger.info(f"✓ dim_time: {result.scalar()} rows")
            
            conn.commit()
            logger.info("✓ Dimensions built successfully")
        except Exception as e:
            conn.rollback()
            logger.error(f"✗ Failed to build dimensions: {str(e)}")
            raise

# Task 4: Build Fact Table
def build_fact_sales():
    """Populate fact_sales table"""
    logger.info("Building fact_sales table...")
    
    engine = create_engine(
        f'postgresql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}'
    )
    
    with engine.connect() as conn:
        try:
            conn.execute("""
                TRUNCATE fact_sales CASCADE;
                INSERT INTO fact_sales (
                    order_id,
                    customer_id,
                    product_id,
                    order_date,
                    quantity,
                    revenue
                )
                SELECT
                    o.order_id,
                    o.customer_id,
                    oi.product_id,
                    DATE(o.order_purchase_timestamp),
                    1,
                    oi.price + oi.freight_value
                FROM stg_orders o
                JOIN stg_order_items oi
                ON o.order_id = oi.order_id;
            """)
            result = conn.execute("SELECT COUNT(*) FROM fact_sales")
            row_count = result.scalar()
            logger.info(f"✓ fact_sales: {row_count} rows")
            conn.commit()
        except Exception as e:
            conn.rollback()
            logger.error(f"✗ Failed to build fact table: {str(e)}")
            raise

# Task 5: Quality Checks
def run_quality_checks():
    """Run data quality validation checks"""
    logger.info("Running quality checks...")
    
    engine = create_engine(
        f'postgresql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}'
    )
    
    checks = {
        'Null Revenue': "SELECT COUNT(*) FROM fact_sales WHERE revenue IS NULL",
        'Null Customer ID': "SELECT COUNT(*) FROM fact_sales WHERE customer_id IS NULL",
        'Null Product ID': "SELECT COUNT(*) FROM fact_sales WHERE product_id IS NULL",
        'Negative Revenue': "SELECT COUNT(*) FROM fact_sales WHERE revenue < 0",
        'Orphaned Customers': """
            SELECT COUNT(*) FROM fact_sales fs
            WHERE NOT EXISTS (SELECT 1 FROM dim_customer dc WHERE dc.customer_id = fs.customer_id)
        """,
        'Orphaned Products': """
            SELECT COUNT(*) FROM fact_sales fs
            WHERE NOT EXISTS (SELECT 1 FROM dim_product dp WHERE dp.product_id = fs.product_id)
        """
    }
    
    with engine.connect() as conn:
        all_passed = True
        for check_name, query in checks.items():
            result = conn.execute(query)
            count = result.scalar()
            if count == 0:
                logger.info(f"✓ {check_name}: PASS")
            else:
                logger.warning(f"✗ {check_name}: FAIL ({count} issues)")
                all_passed = False
        
        if all_passed:
            logger.info("✓ All quality checks passed")
        else:
            raise Exception("Quality checks failed")

# Define tasks
task_extract = PythonOperator(
    task_id='extract_data',
    python_callable=extract_data,
    dag=dag,
)

task_load_staging = PythonOperator(
    task_id='load_staging',
    python_callable=load_staging,
    dag=dag,
)

task_build_dims = PythonOperator(
    task_id='build_dimensions',
    python_callable=build_dimensions,
    dag=dag,
)

task_build_fact = PythonOperator(
    task_id='build_fact_sales',
    python_callable=build_fact_sales,
    dag=dag,
)

task_quality_checks = PythonOperator(
    task_id='run_quality_checks',
    python_callable=run_quality_checks,
    dag=dag,
)

# Define task dependencies
task_extract >> task_load_staging >> task_build_dims >> task_build_fact >> task_quality_checks
