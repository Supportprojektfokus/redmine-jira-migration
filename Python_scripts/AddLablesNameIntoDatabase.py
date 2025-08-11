import pandas as pd
import pymysql
from sqlalchemy import create_engine, text

# Datenbankkonfiguration
db_config = {
    'host': 'localhost',
    'user': 'redmine',
    'password': 'admin',
    'database': 'redmine',
    'port': 3307,
    'charset': 'utf8mb4'
}

# Pfad zur CSV-Datei
csv_file_path = '../matched_label.csv'

# SQLAlchemy Engine und Connection erstellen
engine = create_engine(f"mysql+pymysql://{db_config['user']}:{db_config['password']}@"
                       f"{db_config['host']}:{db_config['port']}/{db_config['database']}?charset={db_config['charset']}")

# Überprüfe, ob die Datenbankverbindung funktioniert
try:
    with engine.connect() as conn:
        result = conn.execute(text("SELECT 1"))
        print("Verbindung zur Datenbank hergestellt:", result.fetchone())
except Exception as e:
    print(f"Kann nicht zur Datenbank verbinden: {e}")
    exit(1)  # Beendet das Skript, wenn keine Verbindung zur Datenbank möglich ist

# CSV-Datei einlesen
df = pd.read_csv(csv_file_path, delimiter=';')

# Neue Spalte für die neue ID
df['new_id'] = None

# Verbindung herstellen und Inserts überwachen
with engine.connect() as conn:
    for index, row in df.iterrows():
        # Überprüfe, ob der Eintrag bereits existiert
        stmt = text("SELECT id FROM tags WHERE name = :name")
        result = conn.execute(stmt, {'name': row['label']}).fetchone()

        if result is None:
            # Füge den neuen Label ein, wenn er nicht existiert
            stmt = text("INSERT INTO tags (name) VALUES (:name)")
            try:
                result = conn.execute(stmt, {'name': row['label']})
                new_id = result.lastrowid
                df.at[index, 'new_id'] = new_id
                print(f"Label '{row['label']}' eingefügt mit ID {new_id}.")
            except Exception as e:
                print(f"Fehler beim Einfügen des Labels '{row['label']}': {e}")
        else:
            # Verwende die bestehende ID, wenn der Label bereits existiert
            df.at[index, 'new_id'] = result[0]
            print(f"Label '{row['label']}' existiert bereits mit ID {result[0]}.")

    # Änderungen speichern
    conn.commit()

# Aktualisiere die CSV-Datei
df.to_csv(csv_file_path, sep=';', index=False)

print("CSV-Datei wurde erfolgreich aktualisiert.")
