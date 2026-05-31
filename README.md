# E-Commerce Data Warehouse

A production-ready data warehouse built from the Brazilian E-Commerce Public Dataset (Olist). This project demonstrates a complete ETL pipeline, star schema design, data quality checks, orchestration, and analytics.

## 📊 Dataset Overview

- **99,441** unique customers across Brazil
- **32,951** unique products across multiple categories
- **450,600** sales transactions (2016-2018)
- **$63.4M** total revenue
- **9 CSV files** (121 MB raw data)

## 🏗️ Architecture

```
Raw Data (CSV)
    ↓
    ├─→ ETL Pipeline (Python + Pandas)
    ↓
Staging Layer (5 Tables)
    ├─→ stg_customers
    ├─→ stg_orders
    ├─→ stg_products
    ├─→ stg_order_items
    └─→ stg_payments
    ↓
Star Schema Warehouse
    ├─→ dim_customer (99,441 rows)
    ├─→ dim_product (32,951 rows)
    ├─→ dim_time (634 unique dates)
    └─→ fact_sales (450,600 transactions)
    ↓
Analytics Layer
    ├─→ Power BI Dashboards
    ├─→ SQL Reports
    └─→ Data Quality Monitoring
```

## 🛠️ Tech Stack

| Component | Technology | Version |
|-----------|-----------|---------|
| **Data Processing** | Python | 3.12 |
| | Pandas | 3.0.3 |
| | SQLAlchemy | 2.0.50 |
| **Database** | PostgreSQL | 16 |
| **Orchestration** | Apache Airflow | 2.8.1 |
| **Containerization** | Docker | Latest |
| **Analytics** | Power BI | 2024 |
| **Version Control** | Git | Latest |

## 📁 Project Structure

```
data-warehouse/
├── airflow/
│   └── dags/
│       └── ecommerce_dw_dag.py          # Main orchestration DAG
├── etl/
│   └── load_raw_data.py                 # Data loading script
├── sql/
│   ├── staging_tables.sql               # Staging layer schema
│   ├── warehouse_tables.sql             # Star schema definition
│   ├── powerbi_queries.sql              # Dashboard queries
│   └── data_quality_checks.sql          # Validation queries
├── data/
│   └── raw/                             # CSV dataset (121 MB)
│       ├── olist_customers_dataset.csv
│       ├── olist_orders_dataset.csv
│       ├── olist_products_dataset.csv
│       ├── olist_order_items_dataset.csv
│       ├── olist_order_payments_dataset.csv
│       ├── olist_geolocation_dataset.csv
│       ├── olist_order_reviews_dataset.csv
│       ├── olist_sellers_dataset.csv
│       └── product_category_name_translation.csv
├── docker-compose.yml                  # Multi-container orchestration
├── Dockerfile.airflow                  # Airflow container
├── Dockerfile.postgres                 # PostgreSQL container
├── requirements.txt                    # Python dependencies
├── .gitignore                          # Git ignore rules
└── README.md                           # This file
```

## 🚀 Quick Start

### Prerequisites
- Docker & Docker Compose (recommended)
- OR PostgreSQL 16+ & Python 3.10+

### Option 1: Docker (Recommended)

```bash
# Clone and navigate
git clone https://github.com/Praneethe358/data-warehouse.git
cd data-warehouse

# Start services
docker-compose up -d

# Check services
docker-compose ps

# Access Airflow UI
# Open: http://localhost:8080
# Username: admin
# Password: admin
```

### Option 2: Local Setup

```bash
# 1. Create virtual environment
python3 -m venv venv
source venv/bin/activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Create PostgreSQL database
sudo -u postgres psql -c "CREATE DATABASE ecommerce_dw;"

# 4. Create staging tables
sudo -u postgres psql -d ecommerce_dw -f sql/staging_tables.sql

# 5. Load data
python etl/load_raw_data.py

# 6. Create warehouse schema
sudo -u postgres psql -d ecommerce_dw -f sql/warehouse_tables.sql

# 7. Populate dimensions and facts
sudo -u postgres psql -d ecommerce_dw -f sql/warehouse_tables.sql
```

## 📊 Power BI Dashboard Setup

### Step 1: Install Power BI Desktop
Download from: https://powerbi.microsoft.com/en-us/desktop/

### Step 2: Connect to Database
1. Open Power BI
2. Get Data → PostgreSQL
3. Server: `localhost`
4. Database: `ecommerce_dw`
5. Username: `postgres`
6. Password: `pranii88`

### Step 3: Import Queries
Use queries from `sql/powerbi_queries.sql`:
- Executive Overview (KPIs)
- Monthly Revenue Trend
- Top 10 Categories
- Top 15 Cities
- Product Performance
- Revenue Contribution

### Step 4: Create Visualizations

**Page 1: Executive Overview**
- KPI Cards: Total Revenue, Orders, Customers, AOV
- Gauge Charts: Growth Metrics
- Scorecard: Target vs Actual

**Page 2: Sales Analytics**
- Line Chart: Monthly Revenue Trend
- Bar Chart: Revenue by Category (Top 10)
- Map: Geographic Distribution
- Donut: Revenue Contribution %

**Page 3: Customer Analytics**
- Bar Chart: Top 15 Cities
- Map: Customer Distribution by State
- Scatter: Customer Value vs Order Count
- Table: City Rankings

**Page 4: Product Analytics**
- Bar Chart: Top 20 Products
- Donut: Category Performance
- Heat Map: Category x Region
- Table: Product Metrics

## 🔄 Airflow Orchestration

### DAG Structure

```
extract_data (Python)
    ↓
load_staging (PythonOperator)
    ↓
build_dimensions (PythonOperator)
    ├─→ dim_customer
    ├─→ dim_product
    └─→ dim_time
    ↓
build_fact_sales (PythonOperator)
    └─→ fact_sales
    ↓
run_quality_checks (PythonOperator)
```

### Schedule
- **Default:** Daily at midnight
- **Catchup:** Disabled
- **Retries:** 2 with 5-minute delay

### Access Airflow UI
```
URL: http://localhost:8080
Username: admin
Password: admin
```

### Monitor DAG
1. Navigate to DAGs → `ecommerce_data_warehouse`
2. View task history and logs
3. Trigger manual runs
4. Monitor data lineage

## ✅ Data Quality Checks

Run quality validation:

```bash
sudo -u postgres psql -d ecommerce_dw -f sql/data_quality_checks.sql
```

### Checks Included
- ✓ Null value detection
- ✓ Negative/invalid values
- ✓ Referential integrity
- ✓ Duplicate detection
- ✓ Completeness metrics
- ✓ Date range validation
- ✓ Statistical summaries

### Expected Results
All checks should return 0 issues for production data.

## 📈 Key Metrics & Insights

### Revenue Analysis
- **Total Revenue:** $63,374,212.96
- **Average Order Value:** $140.68
- **Total Transactions:** 450,600

### Top 5 Revenue Categories
1. **Beleza & Saúde** (Health & Beauty) - $5,764,992
2. **Relógios & Presentes** (Watches & Gifts) - $5,222,166
3. **Cama, Mesa & Banho** (Bed, Table & Bath) - $4,966,727
4. **Esporte & Lazer** (Sports & Leisure) - $4,626,626
5. **Informática & Acessórios** (IT & Accessories) - $4,237,090

### Top 5 Cities by Orders
1. **São Paulo** - 71,232 orders (15.8%)
2. **Rio de Janeiro** - 31,348 orders (7.0%)
3. **Belo Horizonte** - 12,576 orders (2.8%)
4. **Brasília** - 9,568 orders (2.1%)
5. **Curitiba** - 7,004 orders (1.6%)

## 🔐 Security Best Practices

1. **Credentials Management**
   - Use environment variables (`.env`)
   - Never commit passwords
   - Rotate secrets regularly

2. **Database Access**
   - Use role-based access control
   - Implement row-level security
   - Audit sensitive queries

3. **Data Privacy**
   - Anonymize PII in development
   - Encrypt sensitive columns
   - Maintain audit logs

## 🧪 Testing

### Unit Tests
```bash
# Run tests
pytest tests/

# Coverage
pytest --cov=etl tests/
```

### Integration Tests
```bash
# Run quality checks
sudo -u postgres psql -d ecommerce_dw -f sql/data_quality_checks.sql
```

## 📚 SQL Queries

### Common Analytics Queries

**Total Revenue by Month**
```sql
SELECT 
    dt.year, dt.month,
    ROUND(SUM(fs.revenue)::NUMERIC, 2) as monthly_revenue
FROM fact_sales fs
JOIN dim_time dt ON fs.order_date = dt.date_id
GROUP BY dt.year, dt.month
ORDER BY dt.year, dt.month;
```

**Top 10 Customers by Spend**
```sql
SELECT 
    dc.customer_id, dc.customer_city,
    COUNT(*) as orders,
    ROUND(SUM(fs.revenue)::NUMERIC, 2) as total_spent
FROM fact_sales fs
JOIN dim_customer dc ON fs.customer_id = dc.customer_id
GROUP BY dc.customer_id, dc.customer_city
ORDER BY total_spent DESC
LIMIT 10;
```

**Category Performance**
```sql
SELECT 
    dp.product_category_name,
    COUNT(*) as orders,
    ROUND(AVG(fs.revenue)::NUMERIC, 2) as avg_order_value,
    ROUND(SUM(fs.revenue)::NUMERIC, 2) as total_revenue
FROM fact_sales fs
JOIN dim_product dp ON fs.product_id = dp.product_id
GROUP BY dp.product_category_name
ORDER BY total_revenue DESC;
```

## 🔍 Troubleshooting

### PostgreSQL Connection Issues
```bash
# Test connection
psql -U postgres -d ecommerce_dw -c "SELECT 1"

# Check logs
sudo tail -f /var/log/postgresql/postgresql.log
```

### Airflow DAG Not Appearing
```bash
# Validate DAG syntax
airflow dags validate

# List all DAGs
airflow dags list

# Check DAG folder
echo $AIRFLOW_HOME/dags
```

### Data Loading Failures
```bash
# Check staging tables
sudo -u postgres psql -d ecommerce_dw -c "\dt stg_*"

# Verify data
sudo -u postgres psql -d ecommerce_dw -c "SELECT COUNT(*) FROM stg_customers;"
```

## 📦 Deployment

### Production Checklist
- [ ] Database backups configured
- [ ] Connection strings secured
- [ ] Airflow DAGs tested
- [ ] Quality checks automated
- [ ] Monitoring alerts set up
- [ ] Documentation updated
- [ ] Access controls configured
- [ ] Disaster recovery plan ready

### Cloud Deployment Options
- **AWS:** RDS (PostgreSQL) + MWAA (Airflow)
- **Azure:** Azure Database for PostgreSQL + Azure Data Factory
- **GCP:** Cloud SQL (PostgreSQL) + Cloud Composer (Airflow)

## 📖 References

- **Dataset:** [Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/olistbr/brazilian-ecommerce)
- **PostgreSQL Docs:** https://www.postgresql.org/docs/
- **Airflow Docs:** https://airflow.apache.org/docs/
- **Power BI Docs:** https://docs.microsoft.com/power-bi/
- **Star Schema:** https://en.wikipedia.org/wiki/Star_schema

## 🤝 Contributing

1. Fork the repository
2. Create feature branch (`git checkout -b feature/enhancement`)
3. Commit changes (`git commit -am 'Add enhancement'`)
4. Push to branch (`git push origin feature/enhancement`)
5. Submit Pull Request

## 📝 License

This project is open source and available under the MIT License.

## 👨‍💼 Contact

- **Author:** Praneeth
- **Email:** praneethpraneeth8888@gmail.com
- **GitHub:** [@Praneethe358](https://github.com/Praneethe358)
- **LinkedIn:** [Praneeth Profile](https://linkedin.com/in/praneeth)

## 🎓 Learning Outcomes

This project demonstrates:
- ✅ ETL pipeline design and implementation
- ✅ Star schema data warehousing
- ✅ SQL optimization and query writing
- ✅ Data quality frameworks
- ✅ Airflow orchestration
- ✅ Docker containerization
- ✅ Git version control
- ✅ Analytics and visualization
- ✅ Production-ready data engineering practices

---

**Last Updated:** May 31, 2026  
**Status:** ✅ Production Ready
