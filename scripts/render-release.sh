#!/bin/sh
# Apply migrations, then load sample data only when the database has no venues.
# Used by the Render build. Safe to run again on every deploy.
set -eu
python -m flask --app app db upgrade
python -m flask --app app seed
