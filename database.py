import sqlite3

DB_NAME = "denars.db"

def get_db_connection():
    db = sqlite3.connect(DB_NAME)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys = ON;")
    
    return db
# used AI for helping me creating the database

def tables_db():
    db=get_db_connection()
    
    db.execute("""
                CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                hash TEXT NOT NULL);
                """)
    
    db.execute("""
                CREATE TABLE IF NOT EXISTS operations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                datetime DATE NOT NULL,
                type TEXT,
                import REAL NOT NULL,
                description TEXT,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE)
                """)
    
    db.commit()
    db.close()

def sql(text, *args):
    db=get_db_connection() 

    try:
        
        cursor = db.execute(text,args)

        if text.strip().upper().startswith(("INSERT", "DELETE", "UPDATE", "CREATE")):
            db.commit()
        else:
            raws = cursor.fetchall()
            return raws

    finally:
        db.close()