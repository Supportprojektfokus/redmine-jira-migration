import pymysql.cursors
import csv

# Verbindungskonfiguration
config = {
    'host': 'localhost',
    'user': 'redmine',
    'password': 'admin',
    'database': 'redmine',
    'port': 3307,
    'charset': 'utf8mb4',
    'cursorclass': pymysql.cursors.DictCursor
}

# Pfad zur CSV-Datei für Prioritäten
csv_file_path = '../matched_priorities.csv'  # Pfad anpassen

# Funktion zum Hinzufügen einer Ticket-Priorität in die Redmine-Datenbank
def add_priority_to_db(name, connection):
    with connection.cursor() as cursor:
        # SQL-Befehl zum Einfügen einer neuen Priorität
        sql = "INSERT INTO enumerations (name, type, active, position, is_default) VALUES (%s, 'IssuePriority', 1, 1, 0)"
        cursor.execute(sql, (name,))
        connection.commit()
        print(f"Ticket-Priorität '{name}' erfolgreich zur Datenbank hinzugefügt.")

# Hauptfunktion
def main():
    with pymysql.connect(**config) as connection:
        with open(csv_file_path, mode='r', encoding='utf-8') as file:
            csv_reader = csv.DictReader(file, delimiter=';')
            for row in csv_reader:
                add_priority_to_db(row['name'], connection)

if __name__ == "__main__":
    main()
