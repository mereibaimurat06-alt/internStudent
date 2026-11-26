#!/bin/bash

set -e

export PGDATA="${PGDATA:-/var/lib/postgresql/data}"

mkdir -p "$PGDATA"

chown postgres:postgres "$PGDATA"

chmod 700 "$PGDATA"

echo "Waiting for PostgreSQL Primary..."

until pg_isready \
    -h db_primary \
    -p 5432 \
    -U "$POSTGRES_USER"
do
    sleep 3
done

printf 'db_primary:5432:*:replicator:%s\n' \
    "$REPLICATION_PASSWORD" > /var/lib/postgresql/.pgpass

chown postgres:postgres /var/lib/postgresql/.pgpass

chmod 600 /var/lib/postgresql/.pgpass

export PGPASSFILE=/var/lib/postgresql/.pgpass

if [ ! -s "$PGDATA/PG_VERSION" ]; then

    echo "Creating standby from primary..."

    find "$PGDATA" -mindepth 1 -maxdepth 1 \
        -exec rm -rf {} +

    gosu postgres pg_basebackup \
        -h db_primary \
        -p 5432 \
        -U replicator \
        -D "$PGDATA" \
        -Fp \
        -Xs \
        -P \
        -R \
        -w

fi

echo "Starting PostgreSQL Standby..."

exec gosu postgres postgres \
    -D "$PGDATA" \
    -c hot_standby=on