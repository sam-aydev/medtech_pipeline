from airflow.sdk import dag, task
from pendulum import datetime
import subprocess
import os



PROJECT_ROOT = "/opt/airflow" 

SCRAPER_DIR = f"{PROJECT_ROOT}/scraper"
DBT_DIR = f"{PROJECT_ROOT}/ebaymed_dbt"
VENV_PYTHON = "python"  
VENV_DBT = "dbt"
VENV_SCRAPY = "scrapy"



@dag()
def medtech_pipeline():

    @task
    def extract_ebay():
        """Runs Ebay Spider"""
        subprocess.run(
            [VENV_SCRAPY, "crawl", "ebay_medical"],
            cwd=SCRAPER_DIR,
            check=True
        )
    
    @task
    def extract_aliexpress():
        """Runs Aliexpress Spider"""
        subprocess.run(
            [VENV_SCRAPY, "crawl", "aliexpress_medical"],
            cwd=SCRAPER_DIR,
            check=True
        )
    
    @task
    def load_to_snowflake():
        """Load data from Minio to Snowflake"""
        subprocess.run(
            [VENV_PYTHON, "load_to_snowflake.py"],
            cwd=PROJECT_ROOT,
            check=True
        )


    @task
    def dbt_snapshot():
        """SCD Type 2 - Capture History"""
        subprocess.run(
            [VENV_DBT, "snapshot"],
            cwd=DBT_DIR,
            check=True
        )

    @task
    def dbt_run():
        """Builds Silver & Gold Models"""
        subprocess.run(
            [VENV_DBT, "run"], 
            cwd=DBT_DIR, 
            check=True
        )

    @task
    def dbt_test():
        """Validates Data Quality"""
        subprocess.run(
            [VENV_DBT, "test"], 
            cwd=DBT_DIR, 
            check=True
        )
    
    extract_tasks = [extract_ebay(), extract_aliexpress()]
    load_task = load_to_snowflake()
    snap_task = dbt_snapshot()
    run_task = dbt_run()
    test_task = dbt_test()

    extract_tasks >> load_task >> snap_task >> run_task >> test_task


medtech_pipeline()
