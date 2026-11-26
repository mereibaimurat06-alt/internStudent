#!/bin/bash

set -e

echo "Configuring PostgreSQL replication..."

psql -v ON_ERROR_STOP=1 \
    --username "$POSTGRES_USER" \
    --dbname "$POSTGRES_DB" \
    --set=replication_password="$REPLICATION_PASSWORD" <<'SQL'

CREATE ROLE replicator
WITH REPLICATION LOGIN
PASSWORD :'replication_password';

SQL

echo "host replication replicator all scram-sha-256" >> "$PGDATA/pg_hba.conf"

echo "Primary replication configuration completed."