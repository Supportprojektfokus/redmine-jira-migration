import xml.etree.ElementTree as ET
import pymysql
import os
from datetime import datetime
from description_utils import format_description

base_dir = os.path.dirname(os.path.abspath(__file__))
output_dir = os.path.join(base_dir, "output")
log_file = os.path.join(output_dir, "comment_import.log")
os.makedirs(output_dir, exist_ok=True)

db_config = {
    'host': 'localhost',
    'user': 'redmine',
    'password': 'admin',
    'database': 'redmine',
    'port': 3307,
    'charset': 'utf8mb4',
    'cursorclass': pymysql.cursors.DictCursor
}

def log_message(msg):
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    try:
        with open(log_file, 'a', encoding='utf-8') as f:
            f.write(f"[{timestamp}] {msg}\n")
    except Exception as e:
        print(f"Log-Fehler: {e}")

def load_issue_mapping():
    mapping_file = os.path.join(output_dir, "issue_mapping.csv")
    issue_mapping = {}
    try:
        with open(mapping_file, 'r', encoding='utf-8') as f:
            for line in f:
                if line.strip() and ';' in line:
                    key, id_str = line.strip().split(';')
                    if key != "XML Key":
                        issue_mapping[key] = int(id_str)
        log_message(f"Geladene Issues: {len(issue_mapping)}")
    except Exception as e:
        log_message(f"Fehler beim Laden des Mappings: {e}")
    return issue_mapping

def clean_datetime(value):
    if not value:
        return datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    clean_value = value.split('+')[0].split('.')[0]
    return datetime.strptime(clean_value, "%Y-%m-%dT%H:%M:%S").strftime("%Y-%m-%d %H:%M:%S")

def main():
    xml_path = 'D:/project_comments.xml'
    connection = None
    
    try:
        connection = pymysql.connect(**db_config)
        cursor = connection.cursor()
        log_message("Datenbankverbindung hergestellt")
        
        issue_mapping = load_issue_mapping()
        if not issue_mapping:
            raise Exception("Kein Issue-Mapping geladen")
            
        tree = ET.parse(xml_path)
        root = tree.getroot()
        log_message("XML Datei geladen")
        
        success_count = 0
        error_count = 0
        
        for issue in root.findall('.//issue'):
            issue_key = issue.get('key')
            issue_id = issue_mapping.get(issue_key)
            
            if not issue_id:
                log_message(f"Keine ID für Issue {issue_key}")
                continue
                
            log_message(f"Verarbeite Issue {issue_key} (ID: {issue_id})")
            
            for comment in issue.findall('.//comments/comment'):
                try:
                    username = comment.find('.//author/username').text
                    cursor.execute("SELECT id FROM users WHERE login = %s", (username,))
                    user_result = cursor.fetchone()
                    author_id = user_result['id'] if user_result else 1
                    
                    body = comment.findtext('body', '')
                    formatted_body, _ = format_description(body)
                    created = clean_datetime(comment.findtext('created', ''))
                    comment_id = comment.get('id', 'unbekannt')
                    
                    cursor.execute("""
                        INSERT INTO journals 
                        (journalized_id, journalized_type, user_id, notes, created_on)
                        VALUES (%s, 'Issue', %s, %s, %s)
                    """, (issue_id, author_id, formatted_body, created))
                    
                    success_count += 1
                    log_message(f"Kommentar {comment_id} erfolgreich eingefügt")
                    
                except Exception as e:
                    error_count += 1
                    log_message(f"Fehler bei Kommentar {comment.get('id', 'unbekannt')}: {str(e)}")
                    
        connection.commit()
        log_message(f"Import abgeschlossen: {success_count} erfolgreich, {error_count} fehlgeschlagen")
        
    except Exception as e:
        log_message(f"Kritischer Fehler: {e}")
        if connection:
            connection.rollback()
    finally:
        if connection:
            connection.close()
            log_message("Datenbankverbindung geschlossen")

if __name__ == "__main__":
    main()