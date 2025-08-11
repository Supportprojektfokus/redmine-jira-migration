import pymysql
import csv
import os
import xml.etree.ElementTree as ET
from datetime import datetime
import re

def export_issues_users_with_jira_and_xml():
    """
    Exportiert Issues aus der Redmine-Datenbank mit zugehörigen Autoren,
    zugewiesenen Benutzern, JIRA-Keys aus der issue_mapping.csv und
    zusätzlichen Informationen aus der ULTRASAT.xml.
    Vor- und Nachnamen werden jeweils in einer Spalte kombiniert.
    Fügt Vergleichsspalten hinzu, die anzeigen, ob die Namen übereinstimmen.
    Bei Vergleich werden [X]-Markierungen ignoriert.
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
    output_file = os.path.join(output_folder, f"redmine_issues_complete_{timestamp}.csv")
    
    mapping_file = os.path.join(output_folder, "issue_mapping.csv")
    xml_file = "D:\\ULTRASAT.xml"
    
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
            
            # Alle issues im XML finden
            issues = root.findall(".//issue")
            print(f"Insgesamt {len(issues)} Issues in XML gefunden.")
            
            for issue in issues:
                key_elem = issue.find(".//key")
                if key_elem is not None and key_elem.text:
                    key = key_elem.text
                    
                    # Creator-Info
                    creator_name = ""
                    creator = issue.find(".//creator")
                    if creator is not None:
                        display_name = creator.find("displayName")
                        if display_name is not None and display_name.text:
                            creator_name = display_name.text
                    
                    # Assignee-Info
                    assignee_name = ""
                    assignee = issue.find(".//assignee")
                    if assignee is not None:
                        display_name = assignee.find("displayName")
                        if display_name is not None and display_name.text:
                            assignee_name = display_name.text
                    
                    # Info speichern
                    xml_data[key] = {
                        'key': key,
                        'creator_name': creator_name,
                        'assignee_name': assignee_name
                    }
            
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
            cursor.execute("SELECT id, firstname, lastname FROM users")
            users = {}
            for user in cursor.fetchall():
                users[user['id']] = user
            
            print(f"Insgesamt {len(users)} Benutzer geladen.")
            
            # Issues im angegebenen ID-Bereich abrufen
            print("Lade Issues im ID-Bereich 1511-3731...")
            query = """
            SELECT i.id, i.subject, i.author_id, i.assigned_to_id
            FROM issues i
            WHERE i.id BETWEEN 1511 AND 3731
            ORDER BY i.id
            """
            cursor.execute(query)
            issues = cursor.fetchall()
            
            print(f"Insgesamt {len(issues)} Issues geladen.")
            
            # CSV-Datei schreiben
            print(f"Exportiere Daten nach {output_file}...")
            with open(output_file, 'w', newline='', encoding='utf-8') as csvfile:
                fieldnames = [
                    'issue_id', 'jira_key', 'subject', 
                    'author_id', 'author_name',
                    'assigned_to_id', 'assigned_name',
                    'xml_key', 'xml_creator_name', 'xml_assignee_name',
                    'author_match', 'assignee_match'
                ]
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames, delimiter=';')
                
                writer.writeheader()
                
                for issue in issues:
                    issue_id_str = str(issue['id'])
                    jira_key = jira_mapping.get(issue_id_str, '')
                    
                    # XML-Daten für diese Issue holen
                    xml_key = ''
                    xml_creator_name = ''
                    xml_assignee_name = ''
                    
                    if jira_key in xml_data:
                        xml_key = xml_data[jira_key]['key']
                        xml_creator_name = xml_data[jira_key]['creator_name']
                        xml_assignee_name = xml_data[jira_key]['assignee_name']
                    
                    # Kombinierte Namen mit Leerzeichen zwischen Vor- und Nachname erstellen
                    author_name = ''
                    if issue['author_id'] is not None and issue['author_id'] in users:
                        firstname = users[issue['author_id']].get('firstname', '')
                        lastname = users[issue['author_id']].get('lastname', '')
                        if firstname or lastname:
                            author_name = f"{firstname} {lastname}".strip()
                    
                    assigned_name = ''
                    if issue['assigned_to_id'] is not None and issue['assigned_to_id'] in users:
                        firstname = users[issue['assigned_to_id']].get('firstname', '')
                        lastname = users[issue['assigned_to_id']].get('lastname', '')
                        if firstname or lastname:
                            assigned_name = f"{firstname} {lastname}".strip()
                    
                    # Vergleich der Namen und Setzen der Boolean-Werte
                    # Verwenden der clean_name-Funktion, um [X] zu entfernen
                    author_match = "FALSE"
                    if author_name and xml_creator_name:
                        author_name_clean = clean_name(author_name)
                        creator_name_clean = clean_name(xml_creator_name)
                        if author_name_clean == creator_name_clean:
                            author_match = "TRUE"
                    
                    assignee_match = "FALSE"
                    if assigned_name and xml_assignee_name:
                        assigned_name_clean = clean_name(assigned_name)
                        assignee_name_clean = clean_name(xml_assignee_name)
                        if assigned_name_clean == assignee_name_clean:
                            assignee_match = "TRUE"
                    
                    row = {
                        'issue_id': issue['id'],
                        'jira_key': jira_key,
                        'subject': issue['subject'],
                        'author_id': issue['author_id'],
                        'author_name': author_name,
                        'assigned_to_id': issue['assigned_to_id'],
                        'assigned_name': assigned_name,
                        'xml_key': xml_key,
                        'xml_creator_name': xml_creator_name,
                        'xml_assignee_name': xml_assignee_name,
                        'author_match': author_match,
                        'assignee_match': assignee_match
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
    export_issues_users_with_jira_and_xml()