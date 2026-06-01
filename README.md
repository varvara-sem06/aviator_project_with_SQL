# Airspace Monitoring System

A Python-based tool that collects real-time aircraft data over selected countries using open APIs, stores everything in PostgreSQL, and provides clean, queryable access through a custom DBManager class.

## Tech Stack

- Python 3.8+
- PostgreSQL
- psycopg2-binary
- requests
- flake8, pylint, black, isort

## Project Structure
aviator_projet_sql/
│
├── sql/
│ └── create_tables.sql
│
├── src/
│ ├── init.py
│ ├── config.py
│ ├── nominatim_client.py
│ ├── opensky_client.py
│ ├── db_manager.py
│ └── main.py
│
├── .flake8
├── .gitignore
├── requirements.txt
└── README.md

text

## How It Works

The project uses two open APIs:

- Nominatim API to get geographic bounding boxes for selected countries
- OpenSky API to pull real-time aircraft data within those boundaries

Data is parsed from JSON, inserted into PostgreSQL, and made available for analysis through the DBManager class.

## DBManager Methods

| Method | Description |
|--------|-------------|
| `get_countries_and_aeroplanes_count()` | Countries and number of aircraft above each |
| `get_all_aeroplanes()` | All aircraft currently in the dataset |
| `get_avg_speed()` | Average speed across all aircraft (m/s) |
| `get_aeroplanes_with_higher_speed()` | Aircraft flying above average speed |
| `get_aeroplanes_with_keyword(keyword)` | Aircraft whose callsign contains a given keyword |
| `get_statistics()` | General data summary and statistics |


