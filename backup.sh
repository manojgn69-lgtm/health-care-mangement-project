#!/bin/sh
# Simple backup: dumps all data to backups/ (works with any DB). For PostgreSQL also consider pg_dump.
mkdir -p backups
python manage.py dumpdata --natural-foreign --natural-primary -e contenttypes -e auth.permission \
  --indent 2 > backups/hms_$(date +%Y%m%d_%H%M%S).json && echo "Backup saved in backups/"
# Restore: python manage.py loaddata backups/<file>.json
