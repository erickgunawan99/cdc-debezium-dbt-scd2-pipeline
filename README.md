<img width="2816" height="1536" alt="Gemini_Generated_Image_al1wzmal1wzmal1w" src="https://github.com/user-attachments/assets/7897eb8e-02a1-4b5b-8707-c956c5918659" />


This project implements a robust Change Data Capture (CDC) pipeline, moving transactional data from a PostgreSQL source to a Snowflake data warehouse in real-time, followed by historical tracking using dbt.

**Pipeline Flow**
* Data Generation: A Python script simulates live transactions by inserting record updates into a PostgreSQL database.

* CDC Capture (Debezium): A Debezium connector monitors the PostgreSQL Write-Ahead Log (WAL) to capture row-level changes (Insert, Update, Delete).

* Streaming (Kafka): These changes are streamed as events into dedicated Kafka topics.

* Ingestion (Snowflake Connector): The Debezium Snowflake connector consumes the Kafka topics and sinks the raw change events into Snowflake staging tables.

* Transformation (dbt SCD Type 2): A dbt project runs Snapshots on the raw Snowflake tables to build Slowly Changing Dimension (SCD) Type 2 tables, preserving the full history of record changes over time.

**Infrastructure: Postgres WAL Configuration**
To enable CDC, PostgreSQL must be configured to log sufficient detail for Debezium to reconstruct data changes. This is handled via a custom entrypoint script (init-wal-archive.sh) that modifies the Write-Ahead Log settings:

wal_level = 'logical': Required for CDC; it tells Postgres to write the necessary information to the WAL to decode row changes.

wal_keep_size / max_wal_size: Ensures sufficient WAL retention (2GB to 4GB) to prevent the log from being recycled before Debezium can read it during high-traffic periods.

archive_mode = on: Enables WAL archiving, which acts as a fail-safe by copying completed WAL segments to a dedicated archive directory (/var/lib/postgresql/wal_archive).

archive_timeout: Forces a WAL switch every 300 seconds, ensuring that even low-traffic tables have their changes archived and shipped promptly.
