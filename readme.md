# 🏥 MedTech Intelligence Pipeline

An end-to-end ELT pipeline orchestrating medical device data from **eBay** and **AliExpress** into **Snowflake** using **Airflow 3** and **dbt**.

---

## 🌟 Project Overview
This project addresses the challenge of fragmented and volatile pricing in the medical equipment market. By automating the extraction of data from major global marketplaces and centralizing it within a cloud data warehouse, the pipeline provides a **"Single Source of Truth"** for MedTech market intelligence and procurement analysis.



## 🚀 Key Features
* **Automated Extraction**: Robust Scrapy spiders integrated with **ScrapeOps** proxy SDK to bypass anti-bot measures.
* **Scalable Storage**: Local S3-compatible landing zone utilizing **MinIO** for raw JSON batch storage.
* **Modern Transformations**: Modular dbt modeling utilizing **SCD Type 2 snapshots** to track historical price changes over time.
* **Currency Normalization**: Custom dbt macros to dynamically convert **NGN (AliExpress)** to **USD (eBay)** for accurate global comparison.
* **Data Quality**: Rigorous automated testing using both **Generic dbt tests** (uniqueness, null checks) and **Singular SQL tests** (price validation).

## 🏗 Data Architecture
The data follows a traditional Medallion architecture:
1.  **Bronze (Raw)**: Raw JSON ingestion from spiders via Python loaders into Snowflake landing tables.
2.  **Silver (Staged)**: Cleaned, deduplicated, and casted data models where business logic and currency normalization are applied.
3.  **Gold (Analytics)**: Optimized fact and dimension tables ready for BI tools like Power BI or Streamlit.

## 🛠 Tech Stack
* **Orchestration**: Apache Airflow 3 (Dockerized)
* **Storage**: MinIO (S3 Landing), Snowflake (Data Warehouse)
* **Transformation**: dbt Core (1.11+)
* **Extraction**: Scrapy + ScrapeOps
* **Environment**: Python 3.12, Docker Compose, WSL2

## 🚦 Getting Started

### Prerequisites
* Docker & Docker Compose installed.
* A Snowflake account (Trial version works great).
* A ScrapeOps API Key for proxy management.

### Installation & Setup
1.  **Clone the repository**:
    ```bash
    git clone [https://github.com/sam-aydev/medtech_pipeline.git](https://github.com/sam-aydev/medtech_pipeline)
    cd medtech_intelligence
    ```

2.  **Configure environment variables**:
    ```bash
    cp .env.example .env
    # Open .env and add your Snowflake and ScrapeOps credentials
    ```

3.  **Launch the infrastructure**:
    ```bash
    docker compose up -d
    ```

4.  **Access the Pipeline**:
    * **Airflow UI**: `http://localhost:8080` (Default: `airflow`/`airflow`)
    * **MinIO Console**: `http://localhost:9001` (Default: `minioadmin`/`minioadmin`)

## 🧪 Testing & Documentation
To ensure data integrity, you can run the dbt test suite manually:

```bash
# Run generic and singular tests
docker exec -it medtech_intelligence-airflow-worker-1 bash -c "cd /opt/airflow/ebaymed_dbt && dbt test"

# Generate and serve documentation
docker exec -it medtech_intelligence-airflow-worker-1 bash -c "cd /opt/airflow/ebaymed_dbt && dbt docs generate"