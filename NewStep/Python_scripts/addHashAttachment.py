import os
import pymysql
import hashlib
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

base_dir = os.path.dirname(__file__)
output_log_path = os.path.join(base_dir, "output", "addHashAttachmant.txt")

def log_message(message, output_path):
    """Schreibt Meldungen sowohl in die Konsole als auch in eine Datei"""
    print(message)
    try:
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        with open(output_path, 'a', encoding='utf-8') as f:
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            f.write(f"[{timestamp}] {message}\n")
    except Exception as e:
        print(f"Fehler beim Schreiben ins Log: {e}")

def calculate_sha256(file_path):
    """ Berechnet den SHA-256 Hash für eine gegebene Datei. """
    sha256_hash = hashlib.sha256()
    try:
        with open(file_path, "rb") as f:
            for byte_block in iter(lambda: f.read(4096), b""):
                sha256_hash.update(byte_block)
        return sha256_hash.hexdigest()
    except FileNotFoundError:
        log_message(f"Datei nicht gefunden: {file_path}", output_log_path)
        return None

def update_attachments():
    connection = pymysql.connect(**db_config)
    try:
        with connection.cursor() as cursor:
            # Nur Attachments ohne Hash abfragen
            sql = """
                SELECT id, disk_filename, disk_directory 
                FROM attachments 
                WHERE digest IS NULL OR digest = ''
            """
            cursor.execute(sql)
            attachments = cursor.fetchall()
            
            log_message(f"Starte Verarbeitung von {len(attachments)} Attachments", output_log_path)
            
            for attachment in attachments:
                # Pfad korrekt zusammenbauen
                base_path = os.path.normpath(r'C:\Users\Heribert\Redmine_Desy\redmine-data')
                file_path = os.path.join(base_path, 
                                       attachment['disk_directory'],
                                       attachment['disk_filename'])
                # Backslashes durch Forward-Slashes ersetzen
                file_path = file_path.replace('\\', '/')
                
                log_message(f"Verarbeite Datei: {file_path}", output_log_path)
                
                # Hash-Wert berechnen
                hash_wert = calculate_sha256(file_path)
                if hash_wert:
                    # Speichern des Hash-Werts im Feld 'digest'
                    update_sql = "UPDATE attachments SET digest = %s WHERE id = %s"
                    cursor.execute(update_sql, (hash_wert, attachment['id']))
                    log_message(f"Hash gespeichert für ID {attachment['id']}: {hash_wert}", output_log_path)
                else:
                    log_message(f"Kein Hash berechnet für ID {attachment['id']}", output_log_path)
            
            # Änderungen in der Datenbank speichern
            connection.commit()
            log_message("Verarbeitung abgeschlossen", output_log_path)
            
    except Exception as e:
        error_msg = f"Ein Fehler ist aufgetreten: {e}"
        print(error_msg)
        log_message(error_msg, output_log_path)
    finally:
        connection.close()
        log_message("Datenbankverbindung geschlossen", output_log_path)

if __name__ == "__main__":
    update_attachments()