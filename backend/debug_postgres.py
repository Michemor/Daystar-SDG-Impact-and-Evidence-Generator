
import psycopg2
from urllib.parse import urlparse

common_urls = [
    "postgres://postgres:postgres@localhost:5432/daystar_sdg",
    "postgres://postgres:password@localhost:5432/daystar_sdg",
    "postgres://postgres:1234@localhost:5432/daystar_sdg",
    "postgres://postgres@localhost:5432/daystar_sdg", # Attempt empty password over TCP
    "postgres://postgres@/daystar_sdg", # Attempt peer/socket auth (host omitted)
    "postgres://bantu@/daystar_sdg", # Attempt current user via peer/socket
    "postgres://bantu@localhost:5432/daystar_sdg", # Attempt current user via TCP (no password)
]

def try_connect(url):
    try:
        conn = psycopg2.connect(url)
        conn.close()
        print(f"SUCCESS: {url}")
        return True
    except psycopg2.OperationalError as e:
        msg = str(e).strip().split('\n')[0]
        # print(f"FAILED: {url} -> {msg}")
        # Identify specific failure reason
        if 'database "daystar_sdg" does not exist' in msg:
            print(f"DATABASE_MISSING: {url}")
            return 'missing_db'
        return False
    except Exception as e:
        print(f"ERROR: {url} -> {e}")
        return False

print("Testing common PostgreSQL connection strings...")
found = False
missing_db_url = None

for url in common_urls:
    result = try_connect(url)
    if result is True:
        found = True
        break
    if result == 'missing_db':
        missing_db_url = url

if not found and missing_db_url:
    print(f"\nPARTIAL SUCCESS: Credentials work but database is missing for: {missing_db_url}")
    print("Action: Create the database.")
elif not found:
    print("\nFAILURE: No common default credentials worked.")
