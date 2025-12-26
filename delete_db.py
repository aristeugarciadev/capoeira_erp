import os

db_file = 'capoeira.db'

if os.path.exists(db_file):
    try:
        os.remove(db_file)
        print(f"Successfully deleted database file: {db_file}")
    except OSError as e:
        print(f"Error deleting file {db_file}: {e}")
else:
    print(f"Database file {db_file} not found. No action taken.")
