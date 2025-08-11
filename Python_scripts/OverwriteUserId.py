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

csv_path = '../matched_users_semicolon.csv'  # Pfad zur CSV-Datei

def update_user_ids_in_csv(csv_path, db_config):
    users_data = []
    # Verbindung zur Datenbank herstellen
    connection = pymysql.connect(**db_config)
    
    with open(csv_path, 'r', newline='', encoding='utf-8') as csvfile:
        reader = csv.DictReader(csvfile, delimiter=';')
        for row in reader:
            # Benutzernamen aus der CSV-Datei holen
            user_name = row['userName']
            # Benutzer-ID aus der Datenbank abfragen
            with connection.cursor() as cursor:
                sql = "SELECT id FROM users WHERE login = %s"
                cursor.execute(sql, (user_name,))
                result = cursor.fetchone()
                if result:
                    # Benutzer-ID in die Zeile schreiben, wenn gefunden
                    row['id'] = result['id']
                else:
                    # Standardwert, falls kein Benutzer gefunden wurde
                    row['id'] = 'Nicht gefunden'
            users_data.append(row)
    
    # Verbindung zur Datenbank schließen
    connection.close()
    
    # CSV-Datei mit aktualisierten Daten überschreiben
    with open(csv_path, 'w', newline='', encoding='utf-8') as csvfile:
        fieldnames = reader.fieldnames if 'id' in reader.fieldnames else reader.fieldnames + ['id']
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames, delimiter=';')
        writer.writeheader()
        writer.writerows(users_data)

# Funktion ausführen
update_user_ids_in_csv(csv_path, db_config)
