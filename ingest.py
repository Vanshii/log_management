import os

# Set Cassandra driver environment variables BEFORE importing anything cassandra.*
os.environ["CASS_DRIVER_NO_EXTENSIONS"] = "1"              # disable C extension
os.environ["CASS_DRIVER_EVENT_LOOP_MANAGER"] = "asyncio"   # use asyncio event loop (Python 3.12+ compatible)

from cassandra.cluster import Cluster
from faker import Faker
from datetime import datetime
import uuid
import random
import time

# -------------------------------------------------------------------
# Setup Cassandra connection
# -------------------------------------------------------------------
cluster = Cluster(['127.0.0.1'])
session = cluster.connect()

# -------------------------------------------------------------------
# Create keyspace and table if not exist
# -------------------------------------------------------------------
session.execute("""
CREATE KEYSPACE IF NOT EXISTS security
WITH REPLICATION = {
  'class': 'SimpleStrategy',
  'replication_factor': 1
};
""")

session.set_keyspace('security')

session.execute("""
CREATE TABLE IF NOT EXISTS logs_by_host (
    host_id text,
    bucket_date text,
    event_time timestamp,
    event_id uuid,
    src_ip text,
    dst_ip text,
    event_type text,
    severity int,
    payload text,
    PRIMARY KEY ((host_id, bucket_date), event_time, event_id)
) WITH CLUSTERING ORDER BY (event_time DESC);
""")

# -------------------------------------------------------------------
# Prepare insert statement
# -------------------------------------------------------------------
insert_stmt = session.prepare("""
INSERT INTO logs_by_host (
    host_id, bucket_date, event_time, event_id, src_ip, dst_ip, event_type, severity, payload
) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?) USING TTL ?
""")

# -------------------------------------------------------------------
# Initialize Faker for synthetic data
# -------------------------------------------------------------------
fake = Faker()
TTL = 90 * 24 * 3600  # 90 days

def bucket_for_time(ts):
    """Return bucket string for grouping logs by hour."""
    return ts.strftime("%Y-%m-%d_%H")

# -------------------------------------------------------------------
# Continuous log ingestion
# -------------------------------------------------------------------
print("🚀 Starting synthetic log ingestion... (Ctrl+C to stop)\n")

try:
    while True:
        host = f"host-{random.randint(1,5)}"
        now = datetime.utcnow()
        bucket = bucket_for_time(now)

        params = (
            host,
            bucket,
            now,
            uuid.uuid4(),
            fake.ipv4(),
            fake.ipv4(),
            random.choice(["AUTH_FAIL", "AUTH_OK", "CONNECTION", "ALERT"]),
            random.randint(1,10),
            fake.sentence(),
            TTL
        )

        session.execute(insert_stmt, params)
        print(f"[+] Inserted log for {host} at {now.isoformat()}")
        time.sleep(0.2)  # simulate real-time stream rate (5 logs/sec)

except KeyboardInterrupt:
    print("\n🛑 Ingestion stopped by user.")
finally:
    cluster.shutdown()
