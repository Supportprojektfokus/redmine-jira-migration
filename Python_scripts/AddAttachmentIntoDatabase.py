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

# Funktion zur Konvertierung des Datumsformats
def convert_date(date_str):
    if date_str is None or pd.isnull(date_str):
        return None
    try:
        date_converted = datetime.strptime(date_str, '%Y-%m-%d %H:%M:%S.%f').strftime('%Y-%m-%d %H:%M:%S')
    except ValueError:
        try:
            date_converted = datetime.strptime(date_str, '%d.%m.%Y %H:%M').strftime('%Y-%m-%d %H:%M:%S')
        except ValueError as e:
            print(f"Konvertierungsfehler: {e} für Datum: {date_str}")
            return None
    print(f"Konvertiertes Datum: {date_converted} für Eingabedatum: {date_str}")
    return date_converted

# API-Schlüssel aus einer Datei lesen
def read_api_key(file_path):
    with open(file_path, 'r') as file:
        api_key = file.read().strip()
    print(f"Gelesener API-Schlüssel: {api_key}")
    return api_key

# Überprüft, ob eine Datei bereits in der Datenbank existiert
def file_exists(cursor, container_id, filename):
    sql = """
    SELECT COUNT(*) as count FROM attachments
    WHERE container_id = %s AND filename = %s
    """
    cursor.execute(sql, (container_id, filename))
    result = cursor.fetchone()
    return result['count'] > 0

# Aktualisiere die matched_attachments.csv basierend auf den gefundenen Zuordnungen und füge in die Datenbank ein
def insert_matched_attachments(matched_attachments_csv_path, db_config):
    attachments_df = pd.read_csv(matched_attachments_csv_path, sep=';', dtype=str)
    attachments_df.columns = attachments_df.columns.str.strip()  # Entfernt Leerzeichen in Spaltennamen
    attachments_df['created_on'] = attachments_df['created'].apply(convert_date)

    connection = pymysql.connect(**db_config)
    try:
        with connection.cursor() as cursor:
            for _, row in attachments_df.iterrows():
                try:
                    author_id = int(row['author'])  # Versuch, in int zu konvertieren
                except ValueError:
                    print(f"Konvertierungsfehler bei der Author-ID: {row['author']}")
                    continue  # Überspringt diesen Eintrag, wenn die Konvertierung fehlschlägt
                
                # Überprüfen, ob die Datei bereits existiert
                if file_exists(cursor, row['issue'], row['filename']):
                    print(f"Datei existiert bereits in der Datenbank: {row['filename']} für container_id: {row['issue']}")
                    continue  # Überspringen, wenn die Datei existiert

                sql = """
                INSERT INTO attachments (container_id, container_type, filename, disk_filename, content_type, author_id, created_on, filesize)
                VALUES (%s, 'Issue', %s, %s, %s, %s, %s, %s)
                """
                cursor.execute(sql, (
                    row['issue'],  # container_id
                    row['filename'],  # filename
                    row['id'] + '.' + row['filename'],  # disk_filename
                    row['mimetype'],  # content_type
                    int(row['author']),  # author_id, umgewandelt zu int
                    row['created_on'],  # created_on
                    row['filesize']))  # filesize

        connection.commit()
    except Exception as e:
        print(f"Ein weiterer Fehler ist aufgetreten: {e}")
    finally:
        connection.close()

# Hauptskript
if __name__ == "__main__":
    api_schluessel_pfad = './api_key.txt'
    api_schluessel = read_api_key(api_schluessel_pfad)  # Hier nur gelesen, für zukünftige Verwendung
    matched_attachments_csv_path = "../matched_attachments.csv"
    
    insert_matched_attachments(matched_attachments_csv_path, db_config)
    
    print("Aktualisierung abgeschlossen.")
