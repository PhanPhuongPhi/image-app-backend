#!/bin/bash
set -e

echo "=== [1/3] Waiting for PostgreSQL database to start... ==="
python -c "
import socket
import time
import os

host = os.environ.get('POSTGRES_SERVER', 'db')
port = int(os.environ.get('POSTGRES_PORT', 5432))

s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
while True:
    try:
        s.connect((host, port))
        s.close()
        break
    except socket.error:
        time.sleep(1)
"
echo "✅ PostgreSQL is ready!"

echo "=== [2/3] Initializing Database Models & Tables... ==="
python -c "
import asyncio
from app.core.database import init_db

asyncio.run(init_db())
print('✅ Database tables initialized successfully!')
"

echo "=== [3/3] Starting FastAPI Application... ==="
exec "$@"
