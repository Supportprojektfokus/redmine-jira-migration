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
issues_df = pd.read_csv(csv_file_path, sep=';')
print("CSV-Datei erfolgreich geladen.")
print(issues_df.head())  # Ausgabe der ersten Zeilen zur Überprüfung

# Verbindung zur Datenbank herstellen
print("Stelle Verbindung zur Datenbank her...")
connection = pymysql.connect(**db_config)
print("Verbindung zur Datenbank hergestellt.")

try:
    with connection.cursor() as cursor:
        # SQL-Abfrage, um alle Beschreibungen aus der Tabelle 'issues' zu erhalten
        sql = "SELECT id, description FROM issues"
        print("Führe SQL-Abfrage aus: SELECT id, description FROM issues")
        cursor.execute(sql)
        results = cursor.fetchall()
        print("SQL-Abfrage erfolgreich ausgeführt.")
        print(f"Anzahl der erhaltenen Einträge: {len(results)}")

        # Muster für 'ULTRASAT-xxx' wobei xxx eine Nummer ist (1-6 Stellen)
        pattern = re.compile(r'ULTRASAT-(\d{1,6})')

        for row in results:
            description = row['description']
            print(f"Verarbeite issue_id={row['id']} mit Beschreibung: {description}")
            matches = pattern.findall(description)
            if matches:
                issue_id = row['id']
                for number in matches:
                    key_value = f'ULTRASAT-{number}'
                    print(f"Gefundene Nummer: {key_value}, überprüfe in der CSV-Datei")
                    # Suche nach dem key_value in der CSV-Datei und prüfe, ob new_id gleich issue_id ist
                    matched_row = issues_df[(issues_df['key'] == key_value) & (issues_df['new_id'] == issue_id)][['id', 'key', 'new_id']]
                    if not matched_row.empty:
                        print(f"Gefundener Eintrag für issue_id={issue_id}, key_value={key_value}, new_id={issue_id}:")
                        print(matched_row.to_string(index=False))
                    else:
                        print(f"Kein passender Eintrag in der CSV-Datei gefunden für key={key_value} und new_id={issue_id}")
finally:
    print("Schließe Verbindung zur Datenbank...")
    connection.close()
    print("Datenbankverbindung geschlossen.")
