import pymysql
import re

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

# Verbindung zur Datenbank herstellen
connection = pymysql.connect(**db_config)

try:
    with connection.cursor() as cursor:
        # SQL-Abfrage, um alle Beschreibungen aus der Tabelle 'issues' zu erhalten
        sql = "SELECT id, description FROM issues"
        cursor.execute(sql)
        results = cursor.fetchall()

        # Muster für 'ULTRASAT-xxx' wobei xxx eine Nummer ist (1-6 Stellen)
        pattern = re.compile(r'ULTRASAT-(\d{1,6})')

        for row in results:
            description = row['description']
            matches = pattern.findall(description)
            if matches:
                issue_id = row['id']
                for number in matches:
                    print(f"ID: {issue_id}, Nummer: ULTRASAT-{number}")

finally:
    connection.close()
