# Quick Start Guide

## 5-Minute Setup

### Prerequisites
- Docker installed
- Docker Compose installed
- 8GB RAM available
- 150MB disk space

### Step 1: Clone Repository
```bash
git clone https://github.com/Praneethe358/data-warehouse.git
cd data-warehouse
```

### Step 2: Start Docker Containers
```bash
docker-compose up -d
```

### Step 3: Check Services
```bash
docker-compose ps
```

Expected output:
```
NAME                          STATUS
ecommerce_dw_postgres        Up (healthy)
ecommerce_dw_airflow         Up
```

### Step 4: Access Services

**PostgreSQL**
```
Host: localhost
Port: 5432
Username: postgres
Password: pranii88
Database: ecommerce_dw
```

**Airflow UI**
```
URL: http://localhost:8080
Username: admin
Password: admin
```

---

## Local Setup (Without Docker)

### Step 1: Install Dependencies
```bash
# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install packages
pip install -r requirements.txt
```

### Step 2: Setup PostgreSQL
```bash
# Create database
sudo -u postgres psql -c "CREATE DATABASE ecommerce_dw;"

# Create tables
sudo -u postgres psql -d ecommerce_dw -f sql/staging_tables.sql
sudo -u postgres psql -d ecommerce_dw -f sql/warehouse_tables.sql
```

### Step 3: Load Data
```bash
python etl/load_raw_data.py
```

### Step 4: Verify Installation
```bash
# Check staging tables
sudo -u postgres psql -d ecommerce_dw -c "SELECT COUNT(*) FROM stg_customers;"

# Check warehouse tables
sudo -u postgres psql -d ecommerce_dw -c "SELECT COUNT(*) FROM fact_sales;"
```

---

## Running Airflow DAG

### Option 1: Docker
```bash
# Access Airflow UI
# http://localhost:8080

# Navigate to DAGs
# Find "ecommerce_data_warehouse"
# Click to view

# Trigger DAG
# Click "Trigger DAG" button
```

### Option 2: Command Line
```bash
# Initialize database
airflow db init

# Create admin user
airflow users create \
  --username admin \
  --password admin \
  --firstname Admin \
  --lastname User \
  --role Admin \
  --email admin@example.com

# Start webserver
airflow webserver -p 8080

# In another terminal, start scheduler
airflow scheduler

# Trigger DAG
airflow dags trigger ecommerce_data_warehouse
```

---

## Connecting Power BI

### Step 1: Open Power BI Desktop
- Download from: https://powerbi.microsoft.com/desktop/

### Step 2: Get Data
- Select: Get Data → PostgreSQL
- Enter connection details:
  - Server: localhost
  - Database: ecommerce_dw
  - Username: postgres
  - Password: pranii88

### Step 3: Query Data
- Copy queries from `sql/powerbi_queries.sql`
- Paste into Power BI

### Step 4: Create Dashboard
- See README.md for dashboard design guidelines

---

## Running Quality Checks

```bash
sudo -u postgres psql -d ecommerce_dw -f sql/data_quality_checks.sql
```

Expected output: All checks return 0 issues

---

## Troubleshooting

### Port Already in Use
```bash
# PostgreSQL (5432)
lsof -i :5432
kill -9 <PID>

# Airflow (8080)
lsof -i :8080
kill -9 <PID>
```

### Database Connection Failed
```bash
# Test connection
psql -U postgres -d ecommerce_dw -c "SELECT 1"

# Check PostgreSQL status
sudo systemctl status postgresql
```

### Docker Issues
```bash
# Clean up containers
docker-compose down
docker system prune -a

# Restart
docker-compose up -d
```

---

## Next Steps

1. ✅ Data warehouse built
2. ⬜ Create Power BI dashboard
3. ⬜ Setup Airflow scheduler
4. ⬜ Configure monitoring
5. ⬜ Deploy to cloud

---

For more details, see the main README.md
