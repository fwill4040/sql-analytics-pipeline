\# SQL Analytics Pipeline



An MLOps portfolio project demonstrating SQL data modeling, analytical queries, and a reporting API for SMS spam classification data.



!\[CI](https://github.com/fwill4040/sql-analytics-pipeline/actions/workflows/ci.yml/badge.svg)



\## What it does



Ingests SMS classification results from a data pipeline, stores them in a normalized SQL database, and exposes analytical endpoints for spam trends, accuracy metrics, confidence distributions, and pipeline run history.



\## Analytics endpoints



| Endpoint | Description |

|----------|-------------|

| `GET /analytics/overview` | Total messages, spam rate, accuracy, confidence |

| `GET /analytics/spam-trends` | Daily spam vs ham counts over time |

| `GET /analytics/accuracy` | Confusion matrix — true vs predicted labels |

| `GET /analytics/pipeline-runs` | History of pipeline run metrics |

| `GET /analytics/confidence-distribution` | Prediction confidence bucketed by range |

| `GET /analytics/top-spam` | Highest confidence spam detections |

| `POST /analytics/refresh` | Refresh the daily summary table |



\## Database schema



```sql

messages          -- individual SMS classifications

pipeline\_runs     -- per-run metrics and accuracy

daily\_summary     -- aggregated daily rollup table

```



\## Stack

\- \*\*FastAPI\*\* — REST analytics API

\- \*\*SQLite\*\* — portable SQL database (same concepts as SQL Server)

\- \*\*Pandas\*\* — data seeding and manipulation

\- \*\*pytest\*\* — 7 automated tests

\- \*\*GitHub Actions\*\* — CI/CD



\## Run locally



```bash

pip install -r requirements.txt



python scripts/seed\_data.py



uvicorn app.main:app --host 0.0.0.0 --port 8003

```



Then open http://localhost:8003/docs for the interactive API.



\## Example query



```sql

SELECT

&#x20;   SUBSTR(processed\_at, 1, 10) AS date,

&#x20;   COUNT(\*)                     AS total,

&#x20;   SUM(is\_spam)                 AS spam\_count,

&#x20;   ROUND(AVG(is\_spam)\*100, 2)   AS spam\_rate\_pct

FROM messages

GROUP BY SUBSTR(processed\_at, 1, 10)

ORDER BY date DESC;

```



\## Run tests



```bash

pytest tests/ -v

```



\## Connected projects



This project consumes data produced by:

\- \[spam-classifier-api](https://github.com/fwill4040/spam-classifier-api) — the ML model

\- \[sms-data-pipeline](https://github.com/fwill4040/sms-data-pipeline) — the Airflow pipeline

