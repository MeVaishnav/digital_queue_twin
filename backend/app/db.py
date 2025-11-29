# backend/app/db.py
import os, time
from sqlalchemy import create_engine, text
from dotenv import load_dotenv
load_dotenv()
DATABASE_URL = os.getenv('DATABASE_URL')
engine = create_engine(DATABASE_URL, pool_pre_ping=True)

def init_db():
    # copy init sql into the db container via docker-compose; here we just wait for DB
    # This simple function waits until DB is reachable.
    import sys
    for i in range(30):
        try:
            with engine.connect() as conn:
                conn.execute(text("SELECT 1"))
                print("DB reachable")
                return
        except Exception as e:
            print("Waiting for DB...", e)
            time.sleep(2)
    print("DB not reachable, exiting.")
    sys.exit(1)

if __name__ == "__main__":
    init_db()
