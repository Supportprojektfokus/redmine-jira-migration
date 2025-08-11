import pymysql
import re
import pandas as pd

# Datenbankkonfiguration
db_config = {
    'host': 'localhost',
    'user': 'redmine',
    'password': 'admin',
    'database': 'redmine',
    'port': 3307,
    'charset': 'utf8mb4',
    'cursorclass': pymysql.cursors.DictCursor
}

# CSV-Datei einlesen
csv_file_path = '../issues.csv'
print(f"Lese CSV-Datei von {csv_file_path}...")
try:
    issues_df = pd.read_csv(csv_file_path, sep=';')
    print("CSV-Datei erfolgreich geladen.")
    print(issues_df.head())  # Ausgabe der ersten Zeilen zur Überprüfung
except Exception as e:
    print(f"Fehler beim Laden der CSV-Datei: {e}")
    exit()

# Verbindung zur Datenbank herstellen
print("Stelle Verbindung zur Datenbank her...")
try:
    connection = pymysql.connect(**db_config)
    print("Verbindung zur Datenbank hergestellt.")
except pymysql.MySQLError as e:
    print(f"Fehler bei der Verbindung zur Datenbank: {e}")
    exit()

try:
    with connection.cursor() as cursor:
        # SQL-Abfrage, um alle Notizen aus der Tabelle 'journals' zu erhalten
        sql = "SELECT id, notes FROM journals"
        print("Führe SQL-Abfrage aus: SELECT id, notes FROM journals")
        cursor.execute(sql)
        results = cursor.fetchall()
        print("SQL-Abfrage erfolgreich ausgeführt.")
        print(f"Anzahl der erhaltenen Einträge: {len(results)}")

        # Muster für 'ULTRASAT-xxx' wobei xxx eine Nummer ist (1-6 Stellen)
        pattern = re.compile(r'ULTRASAT-(\d{1,6})')

        for row in results:
            notes = row['notes']
            matches = pattern.findall(notes)
            if matches:
                journal_id = row['id']
                updated_notes = notes  # Start with the original notes
                updated = False  # Flag to check if we need to update the database

                for number in matches:
                    key_value = f'ULTRASAT-{number}'
                    # Suche nach dem key_value in der CSV-Datei
                    matched_row = issues_df[issues_df['key'] == key_value][['id', 'key', 'new_id']]
                    if not matched_row.empty:
                        new_id = matched_row.iloc[0]['new_id']
                        new_key_value = f'##{new_id}'
                        updated_notes = updated_notes.replace(key_value, new_key_value)
                        updated = True

                if updated:
                    print(f"Vorher: {notes}")
                    print(f"Nachher: {updated_notes}")

                    # Notizen in der Datenbank aktualisieren
                    update_sql = "UPDATE journals SET notes = %s WHERE id = %s"
                    try:
                        cursor.execute(update_sql, (updated_notes, journal_id))
                        connection.commit()
                        print(f"Notizen für journal_id={journal_id} aktualisiert.")
                    except pymysql.MySQLError as e:
                        print(f"Fehler beim Aktualisieren der Notizen für journal_id={journal_id}: {e}")
finally:
    print("Schließe Verbindung zur Datenbank...")
    try:
        connection.close()
        print("Datenbankverbindung geschlossen.")
    except pymysql.MySQLError as e:
        print(f"Fehler beim Schließen der Datenbankverbindung: {e}")
