import xml.etree.ElementTree as ET
import pymysql
import pandas as pd
from datetime import datetime
import os
import csv
import json 
from tqdm import tqdm
from description_utils import format_description

base_dir = os.path.dirname(__file__)
output_csv_path = os.path.join(base_dir, "output", "issue_mapping.csv")
output_log_path = os.path.join(base_dir, "output", "putIssueInDatabaseErrors.txt")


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
tracker_id_mapping = {'Aufgabe': 6,'Unteraufgabe':22,}
special_name_mapping = {
    "Shashank Kumar [X]": 17,
    "Vlad Dumitru Berlea": 30,
    "Juan Maria Haces Crespo": 18,
    "Nirmal Kaipachery [X]": 47,
    "Nicola De Simone": 31,
    "Shrinivasrao Ramarao Kulkarni [X]": 49,
    "Rolf Buehler [X]": 46,
    "Mikhail Vasilev [X]": 58,
    "Shay Tau": 37
}

def get_relation_type(xml_type):
    if not xml_type:
        return 'relates'
        
    # Standardmäßig in Kleinbuchstaben umwandeln und Leerzeichen am Anfang/Ende entfernen
    processed_type = xml_type.strip()
    
    relation_mapping = {
        # Standard-Beziehungen
        'relates': 'relates',
        'Relates': 'relates',
        'RELATES': 'relates',
        
        'duplicates': 'duplicates',
        'Duplicates': 'duplicates',
        'DUPLICATES': 'duplicates',
        
        'duplicated': 'duplicated',
        'Duplicated': 'duplicated',
        'DUPLICATED': 'duplicated',
        
        'blocks': 'blocks',
        'Blocks': 'blocks',
        'BLOCKS': 'blocks',
        
        'blocked': 'blocked',
        'Blocked': 'blocked',
        'BLOCKED': 'blocked',
        
        'precedes': 'precedes',
        'Precedes': 'precedes',
        'PRECEDES': 'precedes',
        
        'follows': 'follows',
        'Follows': 'follows',
        'FOLLOWS': 'follows',
        
        'copied_to': 'copied_to',
        'Copied_to': 'copied_to',
        'COPIED_TO': 'copied_to',
        'Copied To': 'copied_to',
        
        'copied_from': 'copied_from',
        'Copied_from': 'copied_from',
        'COPIED_FROM': 'copied_from',
        'Copied From': 'copied_from'
    }
    
    # Versuche erst den exakten Match
    if processed_type in relation_mapping:
        return relation_mapping[processed_type]
        
    # Wenn kein exakter Match, versuche es mit Kleinbuchstaben
    lower_type = processed_type.lower()
    if lower_type in relation_mapping:
        return relation_mapping[lower_type]
        
    # Wenn immer noch kein Match, gib den Standardwert zurück
    return 'relates'

def log_message(message, output_path):
    """Schreibt Meldungen in eine Datei"""
    
    try:
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        with open(output_path, 'a', encoding='utf-8') as f:
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            f.write(f"[{timestamp}] {message}\n")
    except Exception as e:
        print(f"Fehler beim Schreiben ins Log: {e}")

def get_component_id(components_text, connection):
    """Holt die ID der ersten Komponente aus der issue_categories Tabelle"""
    try:
        if not components_text:
            return None
        
        # 1. Erst die erste Komponente nehmen
        # 2. Nur äußere Whitespaces entfernen mit strip()
        # 3. Dann auf 60 Zeichen kürzen
        first_component = components_text.split(',')[0].strip()[:60]
        if not first_component:
            return None
            
        with connection.cursor() as cursor:
            sql = """
                SELECT id 
                FROM issue_categories 
                WHERE project_id = %s AND name = %s
            """
            cursor.execute(sql, (default_project_id, first_component))
            result = cursor.fetchone()
            
            # Debug-Logging
            log_message(f"Suche Component: {first_component}", output_log_path)
            if result:
                log_message(f"Gefundene Component-ID: {result['id']}", output_log_path)
            else:
                log_message(f"Keine Component-ID gefunden für: {first_component}", output_log_path)
                
            return result['id'] if result else None
            
    except Exception as e:
        log_message(f"Fehler beim Ermitteln der Component-ID: {e}", output_log_path)
        return None

def get_status_id(status):
    status_mapping = {
        'Aufgaben': 2,
        'Fertig': 7,
        'Rejected': 6
    }
    return status_mapping.get(status, 2)  


def get_priority_id(priority):
    priority_mapping = {
        'Blocker': 5,      # Immediate
        'Kritisch': 4,     # Urgent
        'Schwer': 3,       # High
        'Medium': 2,       # Normal
        'Unwesentlich': 1, # Low
        'Trivial': 1       # Low
    }
    return priority_mapping.get(priority, 1)


def clean_datetime(value):
    """Bereinigt und formatiert Datums-/Zeitwerte"""
    if not value:
        return datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    try:
        # Timezone oder Millisekunden entfernen
        clean_value = value.split('+')[0].split('.')[0].strip()
        
        # Verschiedene Datumsformate probieren
        if 'T' in clean_value:
            # ISO-Format mit Zeit: 2020-01-17T10:30:15
            dt = datetime.strptime(clean_value, "%Y-%m-%dT%H:%M:%S")
            # log_message(f"Datumsformat mit Zeitangabe erkannt: {value}", output_log_path)
        elif '-' in clean_value and len(clean_value) == 10:
            # Nur Datum: 2020-01-17
            dt = datetime.strptime(clean_value, "%Y-%m-%d")
            # log_message(f"Datumsformat ohne Zeitangabe erkannt: {value}", output_log_path)
        else:
            # Unbekanntes Format, loggen und aktuelle Zeit zurückgeben
            log_message(f"Nicht unterstütztes Datumsformat: {value}", output_log_path)
            raise ValueError(f"Nicht unterstütztes Datumsformat: {value}")
        
        # Formatiertes Datum zurückgeben
        return dt.strftime("%Y-%m-%d %H:%M:%S")
        
    except ValueError as e:
        print(f"Ungültiges Datumsformat: {value}")
        log_message(f"Ungültiges Datumsformat: {value}", output_log_path)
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
        log_message(f"Fehler beim Laden der User aus DB: {e}", output_log_path)
        print(f"Fehler beim Laden der User aus DB: {e}")
        return {}

def get_user_id_from_mapping(fullname, user_mapping):
    if not fullname:
        return default_author_id

    if fullname in special_name_mapping:
        return special_name_mapping[fullname]
    
    name_parts = fullname.strip().lower().split()
    
    if len(name_parts) >= 2:
        first_name = name_parts[0]
        last_name = name_parts[-1]
        search_key = f"{first_name} {last_name}"
        
        for key, user_id in user_mapping.items():
            if search_key == key:
                return user_id
    
    login = name_parts[-1].lower()
    user = user_mapping.get(login, default_author_id)
    
    if user == default_author_id:

        print(f"Nicht gefundener User: {fullname}")

    return user

def insert_labels_to_db(issue_id, issue, connection):
    """
    Fügt Labels (Tags) für ein Issue in die Datenbank ein.
    """
    try:
        # Labels direkt als Liste aus dem Issue Dictionary holen
        labels = issue.get('labels', [])
        if not labels:
            return

        with connection.cursor() as cursor:
            for label in labels:
                if not label or not isinstance(label, str):
                    continue
                    
                label = label.strip()
                if not label:
                    continue
                
                # 1. Prüfe ob das Label bereits in der tags-Tabelle existiert
                cursor.execute("""
                    SELECT id FROM tags 
                    WHERE name = %s
                """, (label,))
                result = cursor.fetchone()
                
                if result:
                    tag_id = result['id']
                else:
                    # 2. Wenn nicht, füge es in die tags-Tabelle ein
                    cursor.execute("""
                        INSERT INTO tags (name) 
                        VALUES (%s)
                    """, (label,))
                    tag_id = cursor.lastrowid
                
                # 3. Prüfe ob das Tagging bereits existiert
                cursor.execute("""
                    SELECT id FROM taggings 
                    WHERE tag_id = %s AND taggable_id = %s AND taggable_type = 'Issue'
                """, (tag_id, issue_id))
                
                if not cursor.fetchone():
                    # 4. Wenn nicht, füge das Tagging ein
                    try:
                        cursor.execute("""
                            INSERT INTO taggings 
                            (tag_id, taggable_id, taggable_type, created_at)
                            VALUES (%s, %s, 'Issue', %s)
                        """, (tag_id, issue_id, issue.get('created')))
                    except Exception as e:
                        print(f"Debug: Fehler beim Erstellen des Taggings für Label {label}: {e}")
            
            connection.commit()
            
    except Exception as e:
        print(f"Debug: Fehler beim Einfügen der Labels für Issue {issue_id}: {e}")
        log_message(f"Fehler beim Einfügen der Labels für Issue {issue_id}: {e}", output_log_path)
        connection.rollback()



def insert_single_issue_link(issue_id, link, issue_mapping, connection):
    """Fügt eine einzelne Issue-Relation in die Datenbank ein."""
    try:
        linked_issue_id = issue_mapping.get(link['issueKey'])
        
        if not linked_issue_id:
            return
            
        with connection.cursor() as cursor:
            # Prüfe ob eine Parent/Child Beziehung existiert
            check_parent_sql = """
                SELECT id, relation_type 
                FROM issue_relations 
                WHERE (issue_from_id = %s AND issue_to_id = %s)
                   OR (issue_from_id = %s AND issue_to_id = %s)
                   AND relation_type = 'parent'
            """
            cursor.execute(check_parent_sql, (issue_id, linked_issue_id, linked_issue_id, issue_id))
            parent_exists = cursor.fetchone()
            
            # Wenn eine Parent-Beziehung existiert, keine weitere Beziehung erstellen
            if parent_exists:
                log_message(f"Parent-Beziehung zwischen Issues {issue_id} und {linked_issue_id} existiert bereits", output_log_path)
                return
            
            # Prüfe ob andere Beziehung existiert
            check_relation_sql = """
                SELECT id FROM issue_relations 
                WHERE (issue_from_id = %s AND issue_to_id = %s)
                   OR (issue_from_id = %s AND issue_to_id = %s)
            """
            cursor.execute(check_relation_sql, (issue_id, linked_issue_id, linked_issue_id, issue_id))
            existing = cursor.fetchone()
            
            if not existing:
                relation_type = get_relation_type(link['type'])
                # Keine zusätzliche Beziehung für Parent/Child erstellen
                if relation_type.lower() not in ['parent', 'subtask']:
                    sql = """
                        INSERT INTO issue_relations 
                        (issue_from_id, issue_to_id, relation_type)
                        VALUES (%s, %s, %s)
                    """
                    cursor.execute(sql, (issue_id, linked_issue_id, relation_type))
                    connection.commit()
            else:
                log_message(f"Beziehung zwischen Issues {issue_id} und {linked_issue_id} existiert bereits", output_log_path)
                
    except Exception as e:
        print(f"Fehler beim Einfügen des Issue-Links für Issue {issue_id}: {e}")
        log_message(f"Fehler beim Einfügen des Issue-Links für Issue {issue_id}: {e}", output_log_path)
        connection.rollback()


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
        log_message(f"Fehler beim Schreiben in CSV: {e}", output_log_path)

def insert_comment_to_db(issue_id, comment, connection, user_mapping):
    try:
        with connection.cursor() as cursor:
            author_id = get_user_id_from_mapping(comment['author'], user_mapping)
            formatted_body, _ = format_description(comment['body'])
            formatted_body = formatted_body.encode('utf-8', 'ignore').decode('utf-8')
            sql = """
                INSERT INTO journals (journalized_id, journalized_type, user_id, notes, created_on)
                VALUES (%(issue_id)s, 'Issue', %(user_id)s, %(notes)s, %(created_on)s)
            """
            data = {
                'issue_id': issue_id,
                'user_id': author_id,
                'notes': formatted_body,
                'created_on': comment['created']
            }
            cursor.execute(sql, data)
            connection.commit()
    except Exception as e:
        print(f"Fehler beim Einfügen des Kommentars: {e}")
        log_message(f"Fehler beim Einfügen des Kommentars: {e}", output_log_path)

        connection.rollback()


def process_all_issue_links(connection, xml_path, user_mapping):
    log_message("Starte Verarbeitung aller Issue-Links...", output_log_path)
    try:
        # Original XML nochmal parsen für die Links
        issues, _   = parse_issues_and_comments_from_xml(xml_path, user_mapping)
        
        # Lade das komplette Mapping einmal
        issue_mapping = {}
        with open(output_csv_path, mode='r', encoding='utf-8') as csvfile:
            reader = csv.DictReader(csvfile, delimiter=';')
            for row in reader:
                issue_mapping[row['XML Key']] = row['Issue ID']
        
        # Zähle die Gesamtanzahl der Links
        total_links = sum(1 for issue in issues if 'issueLinks' in issue for _ in issue['issueLinks'])
        print(f"Anzahl der gefundenen Issue-Links: {total_links}")
        log_message("Anzahl der gefundenen Issue-Links: {total_links}", output_log_path)

        
        # Fortschrittsanzeige für Links
        with tqdm(total=total_links, desc="Verarbeite Issue-Links") as pbar:
            for issue in issues:
                if 'issueLinks' in issue and issue.get('key') in issue_mapping:
                    issue_id = issue_mapping[issue['key']]
                    for link in issue['issueLinks']:
                        # Korrigierte Parameter-Reihenfolge entsprechend der Funktionsdefinition
                        insert_single_issue_link(issue_id, link, issue_mapping, connection)
                        pbar.update(1)
                
        log_message("Link-Verarbeitung abgeschlossen.", output_log_path)
    except Exception as e:
        log_message(f"Fehler bei der Link-Verarbeitung: {e}", output_log_path)
        connection.rollback()

def file_exists(cursor, container_id, filename):
    sql = """
    SELECT COUNT(*) as count FROM attachments
    WHERE container_id = %s AND filename = %s
    """
    cursor.execute(sql, (container_id, filename))
    result = cursor.fetchone()
    return result['count'] > 0

def get_next_lft_rgt(connection, parent_id=None):
    return (1, 2) 



def update_parent_lft_rgt(connection, parent_id):
    """Aktualisiert die lft/rgt Werte des Parent-Tickets"""
    try:
        with connection.cursor() as cursor:
            # Finde den maximalen rgt Wert aller Children
            cursor.execute("""
                SELECT MAX(rgt) as max_child_rgt 
                FROM issues 
                WHERE lft > (SELECT lft FROM issues WHERE id = %s)
                AND rgt < (SELECT rgt FROM issues WHERE id = %s)
            """, (parent_id, parent_id))
            result = cursor.fetchone()
            if result['max_child_rgt']:
                # Update parent's rgt
                cursor.execute("""
                    UPDATE issues 
                    SET rgt = %s 
                    WHERE id = %s
                """, (result['max_child_rgt'] + 1, parent_id))
                connection.commit()
    except Exception as e:
        print(f"Fehler beim Update der Parent lft/rgt Werte: {e}")
        connection.rollback()


def insert_attachment_to_db(issue_id, attachment, issue_key,author_id, connection):
    try:
        with connection.cursor() as cursor:
            if file_exists(cursor, issue_id, attachment['filename']):
                log_message(f"Datei existiert bereits: {attachment['filename']} für Issue {issue_id}", output_log_path)
                return

            
            disk_directory = f"Jira/{issue_key}"  # Nur Issue-Key
            disk_filename = f"{issue_key}_{attachment['filename']}"  

            sql = """
            INSERT INTO attachments (
                container_id, container_type, filename, 
                disk_filename, disk_directory, content_type, 
                author_id, created_on, filesize
            ) VALUES (
                %s, 'Issue', %s, %s, %s, %s, %s, %s, %s
            )
            """
            
            cursor.execute(sql, (
                issue_id,                     # container_id
                attachment['filename'],       # filename
                disk_filename,                # disk_filename (geändert)
                disk_directory,               # disk_directory (geändert)
                attachment['mimetype'],       # content_type
                author_id,                    # author_id
                attachment['created_on'],     # created_on
                attachment['filesize']        # filesize
            ))
            connection.commit()
            
    except Exception as e:
        log_message(f"Fehler beim Einfügen des Attachments {attachment['filename']}: {e}", output_log_path)
        connection.rollback()


def insert_issue_to_db(issue, connection, author_id, assigned_to_id, user_mapping, parent_id=None):
    # print(f"Issue {issue['key']} - XML status: {issue['status']}")
    try:
        formatted_description, tables = format_description(issue['description'])
        formatted_description = formatted_description.encode('utf-8', 'ignore').decode('utf-8')
        enriched_description = f"{issue['key']}\n\n{formatted_description}"

        formatted_summary, _ = format_description(issue['summary'] or 'No Subject')
        formatted_summary = formatted_summary.encode('utf-8', 'ignore').decode('utf-8')

        category_id = get_component_id(issue.get('components'), connection)

        lft, rgt = get_next_lft_rgt(connection, parent_id)

        # Hier fügen wir das start_date hinzu - wir verwenden das created_date ohne Uhrzeit
        start_date = issue['created'].split()[0]  # Format: "YYYY-MM-DD"
        log_message(f"Setze start_date für Issue {issue['key']} auf: {start_date}", output_log_path)
        
        data = {
            'project_id': default_project_id,
            'tracker_id': tracker_id_mapping.get(issue['issuetype'], 6),
            'subject': formatted_summary,
            'description': enriched_description,
            'author_id': author_id,
            'assigned_to_id': assigned_to_id,
            'created_on': issue['created'],
            'updated_on': issue['updated'],
            'start_date': start_date,  # Hier wird das start_date gesetzt
            'due_date': issue['due_date'],
            'status_id': get_status_id(issue['status']),
            'priority_id': get_priority_id(issue['priority']),
            'category_id': category_id,  
            'lock_version': 0,   
            'lft': lft,
            'rgt': rgt
        }

        
        with connection.cursor() as cursor:
            sql = """
                INSERT INTO issues (
                    project_id, tracker_id, subject, description,
                    status_id, priority_id, author_id, assigned_to_id,
                    created_on, updated_on, start_date, due_date, category_id, lock_version,
                    lft, rgt
                ) VALUES (
                    %(project_id)s, %(tracker_id)s, %(subject)s, %(description)s,
                    %(status_id)s, %(priority_id)s, %(author_id)s, %(assigned_to_id)s,
                    %(created_on)s, %(updated_on)s, %(start_date)s, %(due_date)s, %(category_id)s, %(lock_version)s,
                    %(lft)s, %(rgt)s
                )
            """
            cursor.execute(sql, data)
            issue_id = cursor.lastrowid
            connection.commit()
            
            write_issue_to_csv(issue['key'], issue_id, output_csv_path)
            
            for comment in issue['comments']:
                insert_comment_to_db(issue_id, comment, connection, user_mapping)

            # Labels einfügen
            insert_labels_to_db(issue_id, issue, connection)

            for attachment in issue.get('attachments', []):
                insert_attachment_to_db(issue_id, attachment, issue['key'], author_id, connection)
    
            return issue_id 
                
    except Exception as e:
        print(f"Fehler beim Einfügen des Issues {issue['key']}: {e}")
        log_message(f"Fehler beim Einfügen des Issues {issue['key']}: {e}", output_log_path)
        connection.rollback()


def parse_issues_and_comments_from_xml(xml_path, user_mapping):
    """Parse die XML-Datei und gib eine Liste von Issues zurück"""
    tree = ET.parse(xml_path)
    root = tree.getroot()
    issues = []
    subtask_relations = {} 

    for issue in root.findall('.//issue'):
        issue_key = issue.findtext('key', '').strip() 
        created_date = clean_datetime(issue.findtext('created', '').strip())

        # due_date kann None sein
        due_date = None
        
        # Prüfen ob duedate vorhanden ist
        duedate_text = issue.findtext('duedate', '').strip()
        if duedate_text:
            due_date = clean_datetime(duedate_text)
            # log_message(f"Fälligkeitsdatum für Issue {issue_key} gefunden: {duedate_text}", output_log_path)
        else:
            log_message(f"Kein Fälligkeitsdatum für Issue {issue_key} gefunden", output_log_path)

        # Get creator/reporter info
        reporter_elem = issue.find('./reporter')
        reporter = reporter_elem.findtext('displayName', '') if reporter_elem is not None else ''
        
        # Get assignee info
        assignee_elem = issue.find('./assignee')
        assignee = assignee_elem.findtext('displayName', '') if assignee_elem is not None else ''

        comments = []
        for comment in issue.findall('./comment/comments'):
            author_data = comment.find('author')
            author = author_data.findtext('displayName', '') if author_data is not None else ''
            comments.append({
                'author': author,
                'created': clean_datetime(comment.findtext('created', '').strip()),
                'body': comment.findtext('body', '').strip()
            })

        
        links = []
        for link_elem in issue.findall('./issuelinks/item'):
            type_data = eval(link_elem.findtext('type', '{}'))
            outward_issue = eval(link_elem.findtext('outwardIssue', '{}'))
            
            links.append({
                'type': type_data.get('name', ''),
                'issueKey': outward_issue.get('key', ''),
                'summary': outward_issue.get('fields', {}).get('summary', '')
            })
        
        labels = []
        labels_elem = issue.find('./labels')
        if labels_elem is not None:
            for item in labels_elem.findall('item'):
                if item.text:
                    label = item.text.strip()
                    labels.append(label)
        

        attachments = []
        for attachment in issue.findall('./attachment/item'):
            author_data = eval(attachment.findtext('author', '{}'))
            attachments.append({
                'filename': attachment.findtext('filename', '').strip(),
                'mimetype': attachment.findtext('mimeType', '').strip(), 
                'author_id': get_user_id_from_mapping(author_data.get('displayName', ''), user_mapping),
                'created_on': clean_datetime(attachment.findtext('created', '').strip()),
                'filesize': attachment.findtext('size', '0').strip()   
            })


        subtasks_elem = issue.find('./subtasks')
        if subtasks_elem is not None:
            
            for item in subtasks_elem.findall('./item'):
                subtask_key = item.findtext('key', '').strip()
                if subtask_key:
                    parent_key = issue_key
                    subtask_relations[subtask_key] = parent_key
                    log_message(f"Gefundene Parent-Child Beziehung: Parent={parent_key}, Child={subtask_key}", output_log_path)


        issues.append({
            'key': issue.findtext('key', '').strip(),
            'summary': issue.findtext('summary', '').strip() or 'No Summary',
            'description': issue.findtext('description', '').strip() or '',
            'priority': issue.find('.//priority/name').text if issue.find('.//priority/name') is not None else '',
            'issuetype': issue.find('.//issuetype/name').text if issue.find('.//issuetype/name') is not None else '',
            'assignee': assignee,
            'reporter': reporter,
            'status': issue.find('.//status/name').text if issue.find('.//status/name') is not None else '',
            'created': created_date,
            'updated': clean_datetime(issue.findtext('updated', '').strip()),
            'due_date': due_date,
            'comments': comments,
            'labels': labels,
            'issueLinks': links,
            'components': ', '.join([comp.findtext('name', '').strip() 
                                   for comp in issue.findall('./components/item')]),
            'attachments': attachments   
        })
    return issues, subtask_relations

def check_table_state(connection):
    """Prüft den Zustand der issues Tabelle"""
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT COUNT(*) as count FROM issues")
            count = cursor.fetchone()['count']
            print(f"Anzahl der Einträge in issues: {count}")
            
            cursor.execute("SELECT COUNT(*) as null_count FROM issues WHERE lft IS NULL OR rgt IS NULL")
            null_count = cursor.fetchone()['null_count']
            print(f"Einträge mit NULL lft/rgt: {null_count}")
            
            cursor.execute("SELECT id, lft, rgt FROM issues LIMIT 5")
            samples = cursor.fetchall()
            print("Beispielwerte:")
            for sample in samples:
                print(sample)
    except Exception as e:
        print(f"Fehler beim Prüfen der Tabelle: {e}")
        log_message(f"Fehler beim Prüfen der Tabelle: {e}", output_log_path)



def update_parent_relation(connection, subtask_id, parent_id):
    try:
        with connection.cursor() as cursor:
            sql = """
                INSERT INTO issue_relations 
                (issue_from_id, issue_to_id, relation_type)
                VALUES (%s, %s, 'parent')
            """
            cursor.execute(sql, (parent_id, subtask_id))
            connection.commit()
            log_message(f"Parent-Child Beziehung erstellt: Parent {parent_id} - Child {subtask_id}", output_log_path)
    except Exception as e:
        log_message(f"Fehler beim Erstellen der Parent-Child Beziehung: {e}", output_log_path)
        connection.rollback()

def main():
   xml_path = 'D:/ULTRASAT.xml'
   connection = None
   
   try:
       # Datenbankverbindung aufbauen
       connection = pymysql.connect(**db_config)
       print("Datenbankverbindung hergestellt")
       check_table_state(connection)
       
       # User laden
       user_mapping = load_users_from_db(connection)
       if not user_mapping:
           raise Exception("Keine User aus der Datenbank geladen")
           
       # XML parsen
       issues, subtask_relations = parse_issues_and_comments_from_xml(xml_path, user_mapping)
       print(f"Anzahl der gefundenen Issues: {len(issues)}")
       print(f"Gefundene Subtask-Beziehungen: {len(subtask_relations)}")
       
       # Mapping für Issue IDs
       issue_id_mapping = {}
       
       # Erst normale Issues verarbeiten (keine Subtasks)
       for issue in tqdm(issues, desc="Verarbeite normale Issues", unit="Issue"):
           if issue['key'] not in subtask_relations:
               try:
                   # Benutzer IDs ermitteln
                   author_id = get_user_id_from_mapping(issue['reporter'], user_mapping)
                   assigned_to_id = get_user_id_from_mapping(issue['assignee'], user_mapping)
                   
                   # Issue einfügen
                   issue_id = insert_issue_to_db(issue, connection, author_id, assigned_to_id, user_mapping)
                   if issue_id:
                       issue_id_mapping[issue['key']] = issue_id
               except Exception as e:
                   print(f"Fehler bei Issue {issue['key']}: {e}")
                   log_message(f"Fehler bei Issue {issue['key']}: {e}", output_log_path)
                   continue

       # Dann Subtasks verarbeiten
       for issue in tqdm(issues, desc="Verarbeite Subtasks", unit="Issue"):
           if issue['key'] in subtask_relations:
               try:
                   parent_key = subtask_relations[issue['key']]
                   parent_id = issue_id_mapping.get(parent_key)
                   
                   if parent_id:
                       # Parent Info holen
                       with connection.cursor() as cursor:
                           cursor.execute("SELECT lft FROM issues WHERE id = %s", (parent_id,))
                           parent = cursor.fetchone()
                           
                           if parent:
                               parent_lft = parent['lft']
                               
                                                             
                               # Subtask einfügen
                               author_id = get_user_id_from_mapping(issue['reporter'], user_mapping)
                               assigned_to_id = get_user_id_from_mapping(issue['assignee'], user_mapping)
                               issue_id = insert_issue_to_db(issue, connection, author_id, assigned_to_id, user_mapping, parent_id)
                               
                               if issue_id:
                                   issue_id_mapping[issue['key']] = issue_id
                                   # Parent Relation erstellen
                                   update_parent_relation(connection, issue_id, parent_id)

               except Exception as e:
                   print(f"Fehler bei Subtask {issue['key']}: {e}")
                   log_message(f"Fehler bei Subtask {issue['key']}: {e}", output_log_path)
                   continue

       # Zum Schluss alle normalen Links verarbeiten (keine Parent/Child Beziehungen)
       print("Verarbeite Issue Links...")
       for issue in tqdm(issues, desc="Verarbeite Links", unit="Link"):
           if 'issueLinks' in issue and issue.get('key') in issue_id_mapping:
               issue_id = issue_id_mapping[issue['key']]
               for link in issue['issueLinks']:
                   if link['type'].lower() not in ['parent', 'subtask']:
                       insert_single_issue_link(issue_id, link, issue_id_mapping, connection)

   except Exception as e:
       print(f"Kritischer Fehler: {e}")
       log_message(f"Kritischer Fehler: {e}", output_log_path)

   finally:
       if connection:
           connection.close()
           print("Datenbankverbindung geschlossen")



if __name__ == "__main__":
    main()