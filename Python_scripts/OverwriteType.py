import csv
import pymysql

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

# Pfad zur CSV-Datei
csv_path = '../matched_type.csv'

def update_type_ids_in_csv(csv_path, db_config):
    types_data = []
    # Verbindung zur Datenbank herstellen
    connection = pymysql.connect(**db_config)
    
    with open(csv_path, 'r', newline='', encoding='utf-8') as csvfile:
        reader = csv.DictReader(csvfile, delimiter=';')
        for row in reader:
            # Namen aus der CSV-Datei holen
            type_name = row['name']
            # Neue Spalte 'new_id' vorbereiten
            row['new_id'] = None
            # Tracker-ID aus der Datenbank abfragen
            with connection.cursor() as cursor:
                sql = "SELECT id FROM trackers WHERE name = %s"
                cursor.execute(sql, (type_name,))
                result = cursor.fetchone()
                if result:
                    # Neue ID in die Zeile schreiben, wenn gefunden
                    row['new_id'] = result['id']
                else:
                    # Standardwert, falls kein Tracker gefunden wurde
                    row['new_id'] = 'Nicht gefunden'
            types_data.append(row)
    
    # Verbindung zur Datenbank schließen
    connection.close()
    
    # CSV-Datei mit aktualisierten Daten überschreiben
    with open(csv_path, 'w', newline='', encoding='utf-8') as csvfile:
        fieldnames = reader.fieldnames if 'new_id' in reader.fieldnames else reader.fieldnames + ['new_id']
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames, delimiter=';')
        writer.writeheader()
        writer.writerows(types_data)

# Funktion ausführen
update_type_ids_in_csv(csv_path, db_config)
