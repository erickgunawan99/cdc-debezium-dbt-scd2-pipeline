#!/bin/bash
set -e

# Create the archive directory
mkdir -p /var/lib/postgresql/wal_archive

# Write configuration to postgresql.auto.conf
# This file is read on every postgres start
cat >> /var/lib/postgresql/data/postgresql.auto.conf <<EOF
wal_level = 'logical'
wal_keep_size = '2GB'
max_wal_size = '4GB'
archive_mode = on
archive_command = 'test ! -f /var/lib/postgresql/wal_archive/%f && cp %p /var/lib/postgresql/wal_archive/%f'
archive_timeout = 300
EOF

echo "WAL archive configuration written to postgresql.auto.conf"