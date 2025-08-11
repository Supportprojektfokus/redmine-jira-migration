import pandas as pd
import pymysql
from sqlalchemy import create_engine, text
from datetime import datetime

# Datenbankkonfiguration
db_config = {
    'host': 'localhost',
    'user': 'redmine',
    'password': 'admin',
    'database': 'redmine',
    'port': 3307,
    'charset': 'utf8mb4'
}

# SQLAlchemy Engine erstellen
engine = create_engine(f"mysql+pymysql://{db_config['user']}:{db_config['password']}@"
                       f"{db_config['host']}:{db_config['port']}/{db_config['database']}?charset={db_config['charset']}")

# Pfad zur CSV-Datei
csv_file_path = '../matched_label.csv'

# CSV-Datei einlesen
df = pd.read_csv(csv_file_path, delimiter=';')

# Aktuelles Datum und Uhrzeit
current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

# Verbindung herstellen und Daten einfügen
with engine.connect() as conn:
    for index, row in df.iterrows():
        stmt = text("""
            INSERT INTO taggings (tag_id, taggable_id, taggable_type, created_at) 
            VALUES (:tag_id, :taggable_id, 'Issue', :created_at)
        """)
        conn.execute(stmt, {'tag_id': row['new_id'], 'taggable_id': row['issue'], 'created_at': current_time})
    # Änderungen speichern
    conn.commit()

print("Daten wurden erfolgreich in die Datenbank eingefügt.")
