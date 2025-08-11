import pandas as pd
import pymysql
from datetime import datetime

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

# Funktion zur Konvertierung des Datumsformats, unverändert aus der Vorlage
def convert_date(date_str):
    if date_str is None or pd.isnull(date_str):
        return None
    try:
        datetime.strptime(date_str, '%Y-%m-%d %H:%M:%S.%f')
        return datetime.strptime(date_str, '%Y-%m-%d %H:%M:%S.%f').strftime('%Y-%m-%d %H:%M:%S')
    except ValueError:
        try:
            return datetime.strptime(date_str, '%d.%m.%Y %H:%M').strftime('%Y-%m-%d %H:%M:%S')
        except ValueError as e:
            print(f"Konvertierungsfehler: {e} für Datum: {date_str}")
            return None

# CSV-Datei einlesen
matched_actions_df = pd.read_csv('../matched_actions.csv', sep=';', encoding='utf-8-sig')

# Konvertieren der Datumsfelder
matched_actions_df['created_on'] = matched_actions_df['updated'].apply(convert_date)

# Funktion zum Einfügen von Einträgen in die journals Tabelle der Datenbank
def insert_journal_entry(row):
    try:
        with connection.cursor() as cursor:
            sql = """
            INSERT INTO journals (journalized_id, journalized_type, user_id, notes, created_on, private_notes) 
            VALUES (%s, %s, %s, %s, %s, %s)
            """
            values = (
                row['issue'],  # journalized_id
                'Issue',  # journalized_type
                row['author'] if pd.notnull(row['author']) else None,  # user_id, ersetzt NaN mit None
                row['body'] if pd.notnull(row['body']) else None,  # notes, ersetzt NaN mit None
                row['created_on'],  # created_on
                0  # private_notes
            )
            cursor.execute(sql, values)
        connection.commit()
    except Exception as e:
        print(f"Ein Fehler ist aufgetreten: {e}")

# Für jede Zeile in der DataFrame die insert_journal_entry Funktion aufrufen
matched_actions_df.apply(insert_journal_entry, axis=1)

# Datenbankverbindung schließen
connection.close()

print("Einträge in die 'journals' Tabelle wurden hinzugefügt.")
