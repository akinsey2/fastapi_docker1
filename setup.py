import psycopg
import os

# Connect to the database
conninfo = (
    f"host={os.getenv('DB_HOST', 'localhost')} "
    f"port={os.getenv('DB_PORT', '5432')} "
    f"dbname={os.getenv('DB_NAME', 'postgres')} "
    f"user={os.getenv('DB_USER', 'postgres')} "
    f"password={os.getenv('DB_PASSWORD', 'postgres')}"
)
with psycopg.connect(conninfo) as conn:
    # Create a cursor
    with conn.cursor() as cur:
        
        # Create a "users" data table
        cur.execute("""CREATE TABLE IF NOT EXISTS users
                        (id INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY, 
                        first_name  VARCHAR(64), 
                        last_name VARCHAR(64) NOT NULL,
                        email VARCHAR(255),
                        phone VARCHAR(20),
                        address VARCHAR(255),
                        city VARCHAR(64),
                        state VARCHAR(64),
                        zip VARCHAR(10),
                        created_at TIMESTAMP NOT NULL DEFAULT NOW(),
                        updated_at TIMESTAMP NOT NULL DEFAULT NOW())"""
                        )

        # Create an "events" data table
        cur.execute("""CREATE TABLE IF NOT EXISTS events 
                        (id INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY, 
                        event_type  VARCHAR(255),
                        userid INT REFERENCES users(id),
                        payload JSONB NOT NULL,
                        status VARCHAR(63) NOT NULL DEFAULT 'pending',
                        created_at TIMESTAMP NOT NULL DEFAULT NOW(),
                        processed_at TIMESTAMP)"""
                        )