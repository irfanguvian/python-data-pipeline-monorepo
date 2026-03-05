import os
import httpx
import dlt
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

MOCK_SERVER_URL = os.getenv(
    "MOCK_SERVER_URL", "")
DATABASE_URL = os.getenv(
    "DATABASE_URL", "")


class IngestionTracker:
    records_processed = 0


@dlt.resource(table_name="customers", write_disposition="merge", primary_key="customer_id")
def fetch_customers():
    IngestionTracker.records_processed = 0
    page = 1
    limit = 10

    with httpx.Client(timeout=30) as client:
        while True:
            response = client.get(
                f"{MOCK_SERVER_URL}?page={page}&limit={limit}")
            response.raise_for_status()

            data = response.json()
            items = data.get("data", [])
            if not items:
                break

            for item in items:
                if item.get("date_of_birth"):
                    item["date_of_birth"] = datetime.strptime(
                        item["date_of_birth"], "%Y-%m-%d").date()
                if item.get("created_at"):
                    # Handle Z isoformat for older Python versions
                    dt_str = item["created_at"].replace("Z", "+00:00")
                    item["created_at"] = datetime.fromisoformat(dt_str)

            IngestionTracker.records_processed += len(items)
            yield items

            if len(items) < limit:
                break

            page += 1


def run_ingestion_pipeline():
    pipeline = dlt.pipeline(
        pipeline_name="customer_ingest_pipeline",
        destination=dlt.destinations.postgres(credentials=DATABASE_URL),
        dataset_name="public"
    )

    pipeline.run(fetch_customers())
    return IngestionTracker.records_processed
