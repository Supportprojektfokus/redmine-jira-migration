import pymysql
import csv
import os
import xml.etree.ElementTree as ET
from datetime import datetime
import re

def export_watchers_with_jira_and_xml():
    """
    Exportiert Watchers aus der Redmine-Datenbank mit zugehörigen Benutzern,
    JIRA-Keys aus der issue_mapping.csv und zusätzlichen Informationen aus
    der project_watchers.xml-Datei.
    """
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
    
    # Pfade definieren
    output_folder = "..\\output"
    if not os.path.exists(output_folder):
        os.makedirs(output_folder)
        
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_file = os.path.join(output_folder, f"redmine_watchers_complete_{timestamp}.csv")
    
    mapping_file = os.path.join(output_folder, "issue_mapping.csv")
    xml_file = "D:\\project_watchers.xml"
    
    # Hilfsfunktion zum Bereinigen von Namen (entfernt [X] und ähnliche Markierungen)
    def clean_name(name):
        # Entfernt [X] oder andere Markierungen in eckigen Klammern
        name = re.sub(r'\s*\[[^\]]*\]\s*', ' ', name)
        # Entfernt überschüssige Leerzeichen und wandelt in Kleinbuchstaben um
        return name.lower().strip()
    
    try:
        # JIRA-Key zu ID Mapping laden
        print(f"Lade JIRA-Key Mapping aus {mapping_file}...")
        jira_mapping = {}
        id_to_jira = {}  # Umgekehrtes Mapping für späteren Gebrauch
        
        try:
            with open(mapping_file, 'r', encoding='utf-8') as csvfile:
                # Überprüfen, ob die erste Zeile Überschriften enthält
                first_line = csvfile.readline().strip()
                csvfile.seek(0)  # Zurück zum Dateianfang
                
                # Bestimme den Delimiter (sollte Semikolon sein)
                delimiter = ';' if ';' in first_line else ','
                
                # Lese die CSV mit dem erkannten Delimiter
                reader = csv.reader(csvfile, delimiter=delimiter)
                
                # Überschriftenzeile überspringen, falls vorhanden
                if "XML Key" in first_line or "JIRA Key" in first_line or "Key" in first_line:
                    next(reader)
                
                for row in reader:
                    if len(row) >= 2:
                        jira_key = row[0]
                        issue_id = row[1]
                        jira_mapping[issue_id] = jira_key
                        id_to_jira[jira_key] = issue_id
        
            print(f"Insgesamt {len(jira_mapping)} JIRA-Keys geladen.")
        except Exception as e:
            print(f"Warnung beim Laden der Mapping-Datei: {e}")
            print("Der Export wird ohne JIRA-Keys fortgesetzt.")
        
        # XML-Daten laden und verarbeiten
        print(f"Lade XML-Daten aus {xml_file}...")
        xml_data = {}
        
        try:
            tree = ET.parse(xml_file)
            root = tree.getroot()
            
            # Alle Watcher für Issues im XML finden
            issues = root.findall(".//issue")
            print(f"Insgesamt {len(issues)} Issues in XML gefunden.")
            
            for issue in issues:
                issue_key = issue.get("key")
                if not issue_key:
                    continue
                
                # Alle Watcher für dieses Issue finden
                watchers = issue.findall(".//watcher")
                if not watchers:
                    continue
                
                # Speichere Informationen zu jedem Watcher
                watcher_list = []
                for watcher in watchers:
                    username = watcher.find("username")
                    display_name = watcher.find("displayName")
                    
                    if username is not None and username.text and display_name is not None and display_name.text:
                        watcher_info = {
                            'username': username.text,
                            'display_name': display_name.text
                        }
                        watcher_list.append(watcher_info)
                
                # Speichere die Watcher-Liste für dieses Issue
                xml_data[issue_key] = watcher_list
            
            print(f"XML-Daten für {len(xml_data)} Issues geladen.")
        
        except Exception as e:
            print(f"Warnung beim Laden der XML-Datei: {e}")
            print("Der Export wird ohne XML-Daten fortgesetzt.")
        
        # Verbindung zur Datenbank herstellen
        print("Verbinde mit der Redmine-Datenbank...")
        connection = pymysql.connect(**db_config)
        
        with connection.cursor() as cursor:
            # Alle Benutzer abrufen und in ein Dictionary laden für schnellen Zugriff
            print("Lade Benutzerdaten...")
            cursor.execute("SELECT id, firstname, lastname, login FROM users")
            users = {}
            user_logins = {}  # Um Benutzer anhand ihres Logins zu finden
            for user in cursor.fetchall():
                users[user['id']] = user
                if user['login']:
                    user_logins[user['login']] = user['id']
            
            print(f"Insgesamt {len(users)} Benutzer geladen.")
            
            # Watcher im angegebenen ID-Bereich abrufen
            print("Lade Watchers für Issues im ID-Bereich 1511-3731...")
            query = """
            SELECT w.id, w.watchable_id, w.user_id
            FROM watchers w
            WHERE w.watchable_type = 'Issue'
            AND w.watchable_id BETWEEN 1511 AND 3731
            ORDER BY w.watchable_id, w.user_id
            """
            cursor.execute(query)
            watchers = cursor.fetchall()
            
            print(f"Insgesamt {len(watchers)} Watchers geladen.")
            
            # CSV-Datei schreiben
            print(f"Exportiere Daten nach {output_file}...")
            with open(output_file, 'w', newline='', encoding='utf-8') as csvfile:
                fieldnames = [
                    'watcher_id', 'watchable_id', 'jira_key', 
                    'user_id', 'user_name', 'user_login',
                    'xml_watcher_found', 'xml_watcher_name', 'name_match'
                ]
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames, delimiter=';')
                
                writer.writeheader()
                
                for watcher in watchers:
                    watchable_id_str = str(watcher['watchable_id'])
                    jira_key = jira_mapping.get(watchable_id_str, '')
                    
                    # Benutzer-Informationen aus der Datenbank
                    user_id = watcher['user_id']
                    user_name = ''
                    user_login = ''
                    
                    if user_id in users:
                        firstname = users[user_id].get('firstname', '')
                        lastname = users[user_id].get('lastname', '')
                        if firstname or lastname:
                            user_name = f"{firstname} {lastname}".strip()
                        user_login = users[user_id].get('login', '')
                    
                    # XML-Daten für diesen Watcher suchen
                    xml_watcher_found = "FALSE"
                    xml_watcher_name = ""
                    name_match = "FALSE"
                    
                    if jira_key in xml_data:
                        watcher_list = xml_data[jira_key]
                        
                        # Versuche, den Watcher in der XML-Datei zu finden
                        for xml_watcher in watcher_list:
                            # Vergleiche anhand des Benutzernamens
                            if user_login and xml_watcher['username'] == user_login:
                                xml_watcher_found = "TRUE"
                                xml_watcher_name = xml_watcher['display_name']
                                
                                # Überprüfe, ob die Namen übereinstimmen
                                if user_name and xml_watcher_name:
                                    user_name_clean = clean_name(user_name)
                                    xml_name_clean = clean_name(xml_watcher_name)
                                    if user_name_clean == xml_name_clean:
                                        name_match = "TRUE"
                                break
                    
                    row = {
                        'watcher_id': watcher['id'],
                        'watchable_id': watcher['watchable_id'],
                        'jira_key': jira_key,
                        'user_id': user_id,
                        'user_name': user_name,
                        'user_login': user_login,
                        'xml_watcher_found': xml_watcher_found,
                        'xml_watcher_name': xml_watcher_name,
                        'name_match': name_match
                    }
                    writer.writerow(row)
            
            print(f"Export abgeschlossen. Die Datei wurde gespeichert unter: {output_file}")
    
    except Exception as e:
        print(f"Fehler: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        if 'connection' in locals():
            connection.close()
            print("Datenbankverbindung geschlossen.")

if __name__ == "__main__":
    export_watchers_with_jira_and_xml()