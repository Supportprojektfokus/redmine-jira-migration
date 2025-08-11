import pymysql.cursors
import csv

# Verbindungskonfiguration
config = {
    'host': 'localhost',
    'user': 'redmine',
    'password': 'admin',
    'database': 'redmine',
    'port': 3307,
    'cursorclass': pymysql.cursors.DictCursor
}

# Pfad zur CSV-Datei für Tracker
csv_file_path = '../matched_type.csv'  

# Funktion zum Hinzufügen eines Trackers in die Redmine-Datenbank
def add_tracker_to_db(name, description, connection):
    with connection.cursor() as cursor:
        # SQL-Befehl zum Einfügen eines neuen Trackers
        sql = "INSERT INTO trackers (name, description, default_status_id) VALUES (%s, %s, %s)"
        cursor.execute(sql, (name, description, 1))  # Setze default_status_id auf 1
        connection.commit()
        print(f"Tracker '{name}' mit Beschreibung '{description}' erfolgreich zur Datenbank hinzugefügt.")

# Hauptfunktion
def main():
    with pymysql.connect(**config) as connection:
        with open(csv_file_path, mode='r', encoding='utf-8') as file:
            csv_reader = csv.DictReader(file, delimiter=';')
            for row in csv_reader:
                add_tracker_to_db(row['name'], row['description'], connection)

if __name__ == "__main__":
    main()
