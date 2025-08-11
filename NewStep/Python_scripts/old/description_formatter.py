import xml.etree.ElementTree as ET
import pymysql
import pandas as pd
from datetime import datetime
import os
import csv
from tqdm import tqdm
from description_formatter import format_description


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

default_project_id = 2
default_author_id = 1  # Standard Admin-User ID
tracker_id_mapping = {'Aufgabe': 6}
output_csv_path = r'C:\Users\Heribert\Redmine_Desy\NewStep\issue_mapping.csv'

def clean_datetime(value):
    """Bereinigt und formatiert Datums-/Zeitwerte"""
    if not value:
        return datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    try:
        clean_value = value.split('+')[0].split('.')[0]
        dt = datetime.strptime(clean_value, "%Y-%m-%dT%H:%M:%S")
        return dt.strftime("%Y-%m-%d %H:%M:%S")
    except ValueError:
        print(f"Ungültiges Datumsformat: {value}")
        return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

def load_users_from_db(connection):
    """Lädt alle aktiven User aus der Redmine-Datenbank"""
    user_mapping = {}
    try:
        with connection.cursor() as cursor:
            sql = """
                SELECT id, firstname, lastname, login
                FROM users
                WHERE status = 1
            """
            cursor.execute(sql)
            users = cursor.fetchall()
            
            for user in users:
                # Erstelle verschiedene Schlüssel-Varianten für flexibles Matching
                full_name = f"{user['firstname']} {user['lastname']}".strip().lower()
                login_name = user['login'].strip().lower()
                
                user_mapping[full_name] = user['id']
                user_mapping[login_name] = user['id']
                
            print(f"Geladene User aus DB: {len(users)}")
            if users:
                print("Beispiel-Mappings (erste 3):")
                for i, (k, v) in enumerate(list(user_mapping.items())[:3]):
                    print(f"  {k} -> {v}")
            return user_mapping
    except Exception as e:
        print(f"Fehler beim Laden der User aus DB: {e}")
        return {}

def get_user_id_from_mapping(fullname, user_mapping):
    """Versucht eine User-ID zu finden"""
    if not fullname:
        return default_author_id
    key = fullname.strip().lower()
    return user_mapping.get(key, default_author_id)

def get_next_lft_rgt(connection):
    """Berechnet die nächsten lft/rgt Werte"""
    with connection.cursor() as cursor:
        cursor.execute("SELECT COALESCE(MAX(rgt), 0) AS max_rgt FROM issues")
        result = cursor.fetchone()
        next_lft = result['max_rgt'] + 1
        next_rgt = next_lft + 1
        return next_lft, next_rgt

def write_issue_to_csv(xml_key, issue_id, csv_path):
    """Schreibt das Issue-Mapping in eine CSV-Datei"""
    try:
        file_exists = os.path.isfile(csv_path)
        with open(csv_path, mode='a', newline='', encoding='utf-8') as csvfile:
            headers = ['XML Key', 'Issue ID']
            writer = csv.DictWriter(csvfile, fieldnames=headers, delimiter=';')
            if not file_exists:
                writer.writeheader()
            writer.writerow({'XML Key': xml_key, 'Issue ID': issue_id})
    except Exception as e:
        print(f"Fehler beim Schreiben in CSV: {e}")

def insert_comment_to_db(issue_id, comment, connection, user_mapping):
    """Fügt einen Kommentar in die Datenbank ein"""
    try:
        with connection.cursor() as cursor:
            author_id = get_user_id_from_mapping(comment['author'], user_mapping)
            
            sql = """
                INSERT INTO journals (journalized_id, journalized_type, user_id, notes, created_on)
                VALUES (%(issue_id)s, 'Issue', %(user_id)s, %(notes)s, %(created_on)s)
            """
            data = {
                'issue_id': issue_id,
                'user_id': author_id,
                'notes': comment['body'],
                'created_on': comment['created']
            }
            cursor.execute(sql, data)
            connection.commit()
    except Exception as e:
        print(f"Fehler beim Einfügen des Kommentars: {e}")
        connection.rollback()

def insert_issue_to_db(issue, connection, author_id, assigned_to_id, user_mapping):
    try:
        next_lft, next_rgt = get_next_lft_rgt(connection)
        with connection.cursor() as cursor:
            # Beschreibung formatieren und anreichern
            formatted_description = format_description(issue['description'])
            enriched_description = f"{issue['key']}  {formatted_description}"
            
            sql = """
                INSERT INTO issues (
                    project_id, tracker_id, subject, description,
                    status_id, priority_id, author_id, assigned_to_id,
                    created_on, updated_on, due_date, lft, rgt
                ) VALUES (
                    %(project_id)s, %(tracker_id)s, %(subject)s, %(description)s,
                    1, 4, %(author_id)s, %(assigned_to_id)s,
                    %(created_on)s, %(updated_on)s, %(due_date)s, %(lft)s, %(rgt)s
                )
            """
            data = {
                'project_id': default_project_id,
                'tracker_id': tracker_id_mapping.get(issue['issuetype'], 6),
                'subject': issue['summary'],
                'description': enriched_description,  # Formatierte und angereicherte Beschreibung verwenden
                'author_id': author_id,
                'assigned_to_id': assigned_to_id,
                'created_on': issue['created'],
                'updated_on': issue['updated'],
                'due_date': issue['due_date'],
                'lft': next_lft,
                'rgt': next_rgt
            }
            cursor.execute(sql, data)
            issue_id = cursor.lastrowid
            connection.commit()
            
            write_issue_to_csv(issue['key'], issue_id, output_csv_path)
            
            for comment in issue['comments']:
                insert_comment_to_db(issue_id, comment, connection, user_mapping)
                
    except Exception as e:
        print(f"Fehler beim Einfügen des Issues {issue['key']}: {e}")
        connection.rollback()

def parse_issues_and_comments_from_xml(xml_path):
    """Parse die XML-Datei und gib eine Liste von Issues zurück"""
    tree = ET.parse(xml_path)
    root = tree.getroot()
    issues = []

    for issue in root.findall('.//issue'):
        created_date = clean_datetime(issue.findtext('created', '').strip())
        due_date = clean_datetime(issue.findtext('due_date', '').strip())

        comments = []
        for comment in issue.findall('./comments/comment'):
            comments.append({
                'author': comment.findtext('author', '').strip(),
                'created': clean_datetime(comment.findtext('created', '').strip()),
                'body': comment.findtext('body', '').strip()
            })

        issues.append({
            'key': issue.findtext('key', '').strip(),
            'summary': issue.findtext('summary', '').strip() or 'No Summary',
            'description': issue.findtext('description', '').strip() or '',
            'priority': issue.findtext('priority', '').strip(),
            'issuetype': issue.findtext('issuetype', '').strip(),
            'assignee': issue.findtext('assignee', '').strip(),
            'reporter': issue.findtext('reporter', '').strip(),
            'created': created_date,
            'updated': clean_datetime(issue.findtext('updated', '').strip()),
            'due_date': due_date,
            'comments': comments
        })
    return issues

def main():
    xml_path = 'D:/ULTRASAT.xml'
    connection = None
    
    try:
        # Verbindung zur Datenbank herstellen
        connection = pymysql.connect(**db_config)
        print("Datenbankverbindung hergestellt")
        
        # User aus der Datenbank laden
        user_mapping = load_users_from_db(connection)
        if not user_mapping:
            raise Exception("Keine User aus der Datenbank geladen")
            
        # Issues aus XML laden
        issues = parse_issues_and_comments_from_xml(xml_path)
        print(f"Anzahl der gefundenen Issues: {len(issues)}")
        
        # Verarbeite Issues mit Fortschrittsanzeige
        for issue in tqdm(issues, desc="Verarbeite Issues", unit="Issue"):
            try:
                author_id = get_user_id_from_mapping(issue['reporter'], user_mapping)
                assigned_to_id = get_user_id_from_mapping(issue['assignee'], user_mapping)
                insert_issue_to_db(issue, connection, author_id, assigned_to_id, user_mapping)
            except Exception as e:
                print(f"Fehler bei Issue {issue['key']}: {e}")
                continue

    except Exception as e:
        print(f"Kritischer Fehler: {e}")
    finally:
        if connection:
            connection.close()
            print("Datenbankverbindung geschlossen")

if __name__ == "__main__":
    main()
