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

# Funktion zur Konvertierung des Datumsformats
def convert_date(date_str):
    if date_str is None or pd.isnull(date_str):
        return None
    try:
        return datetime.strptime(date_str, '%Y-%m-%d %H:%M:%S.%f').strftime('%Y-%m-%d %H:%M:%S')
    except ValueError:
        try:
            return datetime.strptime(date_str, '%d.%m.%Y %H:%M').strftime('%Y-%m-%d %H:%M:%S')
        except ValueError as e:
            print(f"Konvertierungsfehler: {e} für Datum: {date_str}")
            return None

# Funktion zur Bereinigung von Beschreibungstexten und Kombinierung mit 'key'
def clean_and_combine_description(row):
    key = row['key']
    description = row['description'] if pd.notnull(row['description']) else ''
    description = description.replace('\u200B', '').replace('\u200C', '').replace('\u200D', '').replace('\uFEFF', '')
    combined = f"{key}\n\n{description}"
    combined = combined.encode('utf-8', 'ignore').decode('utf-8').strip()
    return combined

# CSV-Datei einlesen
issues_df = pd.read_csv('../issues.csv', sep=';', encoding='utf-8-sig')

# Bereinigung der 'description'-Spalte und Kombinierung mit 'key'
issues_df['description'] = issues_df.apply(clean_and_combine_description, axis=1)

# Ersetzen von NaN-Werten mit None für die gesamte DataFrame und Konvertieren der Datumsfelder
issues_df = issues_df.where(pd.notnull(issues_df), None)
issues_df['created_on'] = issues_df['created'].apply(convert_date)
issues_df['start_date'] = issues_df['created_on']
issues_df['updated_on'] = issues_df['created'].apply(convert_date)
issues_df['due_date'] = issues_df['duedate'].apply(convert_date)

issues_df['lft'] = 1
issues_df['rgt'] = 2
issues_df['subject'] = issues_df['summary']

# Funktion zum Einfügen von Issues in die Datenbank und Speichern der 'new_id'
def insert_issue(row, index):
    try:
        with connection.cursor() as cursor:
            sql = """
            INSERT INTO issues (project_id, status_id, priority_id, tracker_id, author_id, assigned_to_id, description, created_on, start_date, updated_on, due_date, lft, rgt, subject) 
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """
            values = (
                row['project'],
                row['status'],
                row['priority'],
                row['type'],
                row['creator'],
                row['assignee'] if pd.notnull(row['assignee']) else None,  # Hier sicherstellen, dass None verwendet wird, wenn NaN
                row['description'],
                row['created_on'],
                row['start_date'],
                row['updated_on'],
                row['due_date'],
                row['lft'],
                row['rgt'],
                row['subject']
            )
            cursor.execute(sql, values)
            root_id = cursor.lastrowid
            cursor.execute("UPDATE issues SET root_id = %s WHERE id = %s", (root_id, root_id))
        connection.commit()
        return root_id
    except Exception as e:
        print(f"Ein Fehler ist aufgetreten bei Index {index} mit den Werten: {values}")
        print(f"Detailierter Fehler: {e}")
        return None

# Für jede Zeile in der DataFrame die insert_issue Funktion aufrufen und 'new_id' speichern
issues_df['new_id'] = [insert_issue(row, index) for index, row in issues_df.iterrows()]

# Speichere die aktualisierte DataFrame zurück in die CSV-Datei, überschreibe die ursprüngliche Datei
issues_df.to_csv('C:/Users/Heribert/Redmine_Desy/issues.csv', sep=';', index=False, encoding='utf-8-sig')

# Datenbankverbindung schließen
connection.close()
