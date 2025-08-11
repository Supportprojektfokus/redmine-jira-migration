import xml.etree.ElementTree as ET
import pymysql
import csv
import os
from datetime import datetime

# Konfiguration
base_dir = os.path.dirname(__file__)
output_csv_path = os.path.join(base_dir, "output", "issue_mapping.csv")
output_log_path = os.path.join(base_dir, "output", "putWatcherInDatabaseErrors.txt")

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

def log_message(message, output_path):
    """Schreibt Meldungen in eine Datei"""
    try:
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        with open(output_path, 'a', encoding='utf-8') as f:
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            f.write(f"[{timestamp}] {message}\n")
    except Exception as e:
        print(f"Fehler beim Schreiben ins Log: {e}")

def load_issue_mapping(csv_path):
    """Lädt das Issue-Mapping aus der CSV-Datei"""
    issue_mapping = {}
    try:
        with open(csv_path, mode='r', encoding='utf-8') as csvfile:
            reader = csv.DictReader(csvfile, delimiter=';')
            for row in reader:
                issue_mapping[row['XML Key']] = int(row['Issue ID'])
        return issue_mapping
    except Exception as e:
        log_message(f"Fehler beim Laden des Issue-Mappings: {e}", output_log_path)
        return {}

def insert_watchers_to_db(connection, xml_path, issue_mapping):
    """Fügt Watcher aus XML in die Redmine-Datenbank ein"""
    try:
        # Parse XML
        tree = ET.parse(xml_path)
        root = tree.getroot()
        
        watcher_count = 0
        with connection.cursor() as cursor:
            # Verarbeite jedes Issue
            for issue in root.findall('.//issue'):
                issue_key = issue.get('key')
                if issue_key not in issue_mapping:
                    log_message(f"Issue-Key {issue_key} nicht im Mapping gefunden", output_log_path)
                    continue
                    
                issue_id = issue_mapping[issue_key]
                
                # Verarbeite jeden Watcher
                for watcher in issue.findall('.//watcher'):
                    username = watcher.findtext('username')
                    if not username:
                        log_message(f"Kein Username für Watcher in Issue {issue_key}", output_log_path)
                        continue
                        
                    # Hole user_id aus der users-Tabelle
                    cursor.execute("""
                        SELECT id FROM users 
                        WHERE login = %s AND status = 1
                    """, (username,))
                    user_result = cursor.fetchone()
                    
                    if not user_result:
                        log_message(f"User {username} nicht in der Datenbank gefunden", output_log_path)
                        continue
                    
                    user_id = user_result['id']
                    
                    # Prüfe ob Watcher-Eintrag bereits existiert
                    cursor.execute("""
                        SELECT id FROM watchers 
                        WHERE user_id = %s 
                        AND watchable_id = %s 
                        AND watchable_type = 'Issue'
                    """, (user_id, issue_id))
                    
                    if not cursor.fetchone():
                        # Füge neuen Watcher ein
                        try:
                            cursor.execute("""
                                INSERT INTO watchers (user_id, watchable_id, watchable_type)
                                VALUES (%s, %s, 'Issue')
                            """, (user_id, issue_id))
                            watcher_count += 1
                            print(f"Watcher {username} für Issue {issue_key} hinzugefügt")
                        except Exception as e:
                            log_message(f"Fehler beim Einfügen des Watchers {username} für Issue {issue_key}: {e}", output_log_path)
                    else:
                        print(f"Watcher {username} existiert bereits für Issue {issue_key}")
                        
            connection.commit()
            print(f"\nInsgesamt {watcher_count} neue Watcher eingefügt")
            
    except Exception as e:
        print(f"Fehler beim Einfügen der Watcher: {e}")
        log_message(f"Fehler beim Einfügen der Watcher: {e}", output_log_path)
        connection.rollback()

def main():
    xml_path = 'D:/project_watchers.xml'  
    connection = None
    
    try:
        # Lade Issue-Mapping
        issue_mapping = load_issue_mapping(output_csv_path)
        if not issue_mapping:
            raise Exception("Konnte Issue-Mapping nicht laden")
            
        # Datenbankverbindung aufbauen
        connection = pymysql.connect(**db_config)
        print("Datenbankverbindung hergestellt")
        
        # Watcher einfügen
        print("Füge Watcher ein...")
        insert_watchers_to_db(connection, xml_path, issue_mapping)
        
    except Exception as e:
        print(f"Kritischer Fehler: {e}")
        log_message(f"Kritischer Fehler: {e}", output_log_path)
    finally:
        if connection:
            connection.close()
            print("Datenbankverbindung geschlossen")

if __name__ == "__main__":
    main()