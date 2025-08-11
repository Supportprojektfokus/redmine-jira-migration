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

# Pfad zur CSV-Datei
csv_file_path = '../matched_status.csv'

# Funktion zum Hinzufügen eines Ticket-Status in die Redmine-Datenbank
def add_ticket_status_to_db(name, position, connection):
    with connection.cursor() as cursor:
        # SQL-Befehl zum Einfügen eines neuen Status mit der Position
        sql = "INSERT INTO issue_statuses (name, is_closed, position) VALUES (%s, %s, %s)"
        cursor.execute(sql, (name, 0, position))  # Setze is_closed auf 0 (False) und füge Position hinzu
        connection.commit()
        print(f"Ticket-Status '{name}' mit Position {position} erfolgreich zur Datenbank hinzugefügt.")

# Hauptfunktion
def main():
    position = 1  # Startposition
    with pymysql.connect(**config) as connection:
        with open(csv_file_path, mode='r', encoding='utf-8') as file:
            csv_reader = csv.DictReader(file, delimiter=';')
            for row in csv_reader:
                add_ticket_status_to_db(row['name'], position, connection)
                position += 1  # Position für den nächsten Eintrag inkrementieren

if __name__ == "__main__":
    main()
