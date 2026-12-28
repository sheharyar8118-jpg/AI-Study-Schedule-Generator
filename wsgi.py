from app import app, init_db

# Create the SQLite tables when the hosted service starts.
init_db()
