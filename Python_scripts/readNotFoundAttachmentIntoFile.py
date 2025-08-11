import pymysql
import csv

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

def save_to_csv(rows, fieldnames):
    file_path = r'C:\Users\Heribert\Redmine_Desy\notFoundattachments.csv'
    with open(file_path, mode='w', newline='', encoding='utf-8') as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames, delimiter=';')
        writer.writeheader()  # Schreibe die Spaltenüberschriften basierend auf den Feldnamen
        writer.writerows(rows)  # Schreibe alle Zeilen

def fetch_empty_disk_directory():
    try:
        # Verbindung zur Datenbank herstellen
        connection = pymysql.connect(**db_config)
        with connection.cursor() as cursor:
            # SQL-Abfrage, um Zeilen zu finden, wo 'disk_directory' leer ist
            query = "SELECT * FROM attachments WHERE disk_directory IS NULL OR disk_directory = '';"
            cursor.execute(query)
            rows = cursor.fetchall()  # Alle passenden Zeilen abrufen
            if rows:
                fieldnames = [desc[0] for desc in cursor.description]  # Spaltennamen aus der Cursor-Beschreibung extrahieren
                save_to_csv(rows, fieldnames)  # Speichere die Ergebnisse in CSV, wenn es Zeilen gibt
            else:
                print("Keine Einträge mit leerem 'disk_directory' gefunden.")
    except pymysql.MySQLError as e:
        print(f"Es gab einen Fehler bei der Verbindung zur Datenbank: {e}")
    finally:
        if connection:
            connection.close()

# Funktion ausführen
fetch_empty_disk_directory()
