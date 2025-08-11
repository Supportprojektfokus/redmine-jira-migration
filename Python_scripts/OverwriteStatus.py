import pandas as pd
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

# Verbindung zur Datenbank herstellen
connection = pymysql.connect(**db_config)

def fetch_status_id(name):
    # SQL-Abfrage, um ID basierend auf dem Namen zu erhalten
    with connection.cursor() as cursor:
        sql = "SELECT id FROM issue_statuses WHERE name = %s"
        cursor.execute(sql, (name,))
        result = cursor.fetchone()
        return result['id'] if result else None

# CSV-Datei lesen
matched_status_df = pd.read_csv('../matched_status.csv', sep=';')

# Neue ID für jeden Namen in der CSV-Datei suchen und speichern
matched_status_df['new_id'] = matched_status_df['name'].apply(fetch_status_id)

# Geänderte CSV-Datei speichern
matched_status_df.to_csv('../matched_status.csv', index=False, sep=';')

# Datenbankverbindung schließen
connection.close()
