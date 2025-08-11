import pymysql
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

# Verbindung zur Datenbank herstellen
connection = pymysql.connect(**db_config)

def fetch_id(name):
    # SQL-Abfrage, um ID basierend auf dem Namen zu erhalten
    with connection.cursor() as cursor:
        sql = "SELECT id FROM enumerations WHERE name = %s"
        cursor.execute(sql, (name,))
        result = cursor.fetchone()
        return result['id'] if result else 'Nicht gefunden'

# CSV-Datei mit Semikolon als Trennzeichen lesen
df = pd.read_csv('C:/Users/Heribert/Redmine_Desy/matched_priorities.csv', sep=';')

# Neue ID für jeden Namen in der CSV-Datei suchen und speichern
df['new_id'] = df['name'].apply(fetch_id)

# Geänderte CSV-Datei speichern
df.to_csv('../matched_priorities.csv', index=False, sep=';')

# Datenbankverbindung schließen
connection.close()
