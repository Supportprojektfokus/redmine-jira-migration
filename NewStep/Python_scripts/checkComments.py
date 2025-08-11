import xml.etree.ElementTree as ET
import pymysql
import os
import re
import traceback
from datetime import datetime
from description_utils import format_description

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

def clean_datetime(value):
    """Bereinigt Datums-/Zeitwerte"""
    if not value:
        return datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    clean_value = value.split('+')[0].split('.')[0]
    return datetime.strptime(clean_value, "%Y-%m-%dT%H:%M:%S").strftime("%Y-%m-%d %H:%M:%S")

def load_issue_mapping(csv_path):
    """Lädt das Issue-Mapping aus der CSV-Datei"""
    mapping = {}
    try:
        with open(csv_path, 'r', encoding='utf-8') as csvfile:
            for line in csvfile:
                if line.strip() and ';' in line:
                    key, id_str = line.strip().split(';')
                    if key != "XML Key":
                        mapping[key] = int(id_str)
    except Exception as e:
        print(f"Fehler beim Lesen des Issue-Mappings: {e}")
    return mapping

def get_xml_comments(xml_path):
    """Liest alle Kommentare aus der XML-Datei"""
    tree = ET.parse(xml_path)
    root = tree.getroot()
    xml_comments = []
    
    total_issues = 0
    total_comments = 0
    
    for issue in root.findall('.//issue'):
        total_issues += 1
        issue_key = issue.get('key')
        comments = issue.findall('.//comments/comment')
        total_comments += len(comments)
        
        for comment in comments:
            body = comment.findtext('body', '')
            formatted_body, _ = format_description(body)
            username = comment.find('.//author/username').text if comment.find('.//author/username') is not None else None
            
            xml_comments.append({
                'issue_key': issue_key,
                'comment_id': comment.get('id', 'unbekannt'),
                'body': formatted_body,
                'username': username,
                'created': clean_datetime(comment.findtext('created', ''))
            })
    
    print(f"\nXML Statistik:")
    print(f"- Gesamtanzahl Issues: {total_issues}")
    print(f"- Gesamtanzahl Kommentare: {total_comments}")
    print(f"- Erfolgreich geparste Kommentare: {len(xml_comments)}")
    
    return xml_comments

def get_db_comments(connection, issue_mapping):
    """Liest alle Kommentare aus der Datenbank"""
    try:
        # Erstelle reverse mapping für issue IDs
        reverse_mapping = {v: k for k, v in issue_mapping.items()}
        db_comments = []
        
        with connection.cursor() as cursor:
            # Gesamtanzahl ermitteln
            cursor.execute("""
                SELECT COUNT(*) as total 
                FROM journals 
                WHERE journalized_type = 'Issue'
            """)
            total_count = cursor.fetchone()['total']
            print(f"Gesamtanzahl Journaleinträge in DB: {total_count}")
            
            # Differenz berechnen
            entries_to_skip = total_count - 19930
            print(f"Überspringe die ersten {entries_to_skip} Einträge")
            
            # Dann detaillierte Abfrage mit LIMIT und OFFSET
            sql = """
                SELECT j.*, u.login as username, u.id as user_id
                FROM journals j
                LEFT JOIN users u ON j.user_id = u.id
                WHERE j.journalized_type = 'Issue'
                ORDER BY j.id ASC
                LIMIT 19930 OFFSET %s
            """
            cursor.execute(sql, (entries_to_skip,))
            results = cursor.fetchall()
            
            mapped_count = 0
            unmapped_count = 0
            empty_notes_count = 0
            
            for row in results:
                issue_key = reverse_mapping.get(row['journalized_id'])
                
                # Zähle leere Notizen
                if not row['notes'] or row['notes'].strip() == '':
                    empty_notes_count += 1
                    continue
                
                if issue_key:
                    mapped_count += 1
                    db_comments.append({
                        'issue_key': issue_key,
                        'body': row['notes'],
                        'username': row['username'],
                        'created': row['created_on'].strftime("%Y-%m-%d %H:%M:%S"),
                        'user_id': row['user_id'],
                        'journal_id': row['id']
                    })
                else:
                    unmapped_count += 1
            
            print(f"\nDB Statistik:")
            print(f"- Gesamtanzahl Journaleinträge: {total_count}")
            print(f"- Analysierte Einträge: {len(results)}")
            print(f"- Einträge mit leerem Kommentar: {empty_notes_count}")
            print(f"- Einträge mit mapping: {mapped_count}")
            print(f"- Einträge ohne mapping: {unmapped_count}")
                    
        return db_comments
                
    except Exception as e:
        print(f"Fehler beim Lesen der Datenbank-Kommentare: {e}")
        return []

def clean_comment_text(text):
    """Bereinigt den Kommentartext für den Vergleich"""
    if not text:
        return ""
        
    # Kompiliere den regulären Ausdruck einmal
    pattern = re.compile(r'ULTRASAT-\d+\s*\n?')
    
    # Entferne ULTRASAT-Nummern
    text = pattern.sub('', text)
    
    # Entferne Leerzeichen am Anfang und Ende
    text = text.strip()
    
    return text

def compare_comments(xml_comments, db_comments):
    """Vergleicht die Kommentare aus XML und Datenbank"""
    print("Starte Kommentarvergleich...")
    
    # Vorverarbeite alle DB-Kommentare einmal
    print("Bereinige DB-Kommentare...")
    cleaned_db_comments = {}
    for db_comment in db_comments:
        key = (db_comment['issue_key'], db_comment['username'])
        if key not in cleaned_db_comments:
            cleaned_db_comments[key] = []
        cleaned_db_comments[key].append({
            **db_comment,
            'cleaned_body': clean_comment_text(db_comment['body'])
        })
    
    matched = []
    unmatched_xml = []
    count = 0
    total = len(xml_comments)
    
    # Vergleiche XML-Kommentare mit DB-Kommentaren
    print("Vergleiche Kommentare...")
    for xml_comment in xml_comments:
        count += 1
        if count % 1000 == 0:
            print(f"Fortschritt: {count}/{total} Kommentare verarbeitet")
            
        match_found = False
        xml_body = clean_comment_text(xml_comment['body'])
        key = (xml_comment['issue_key'], xml_comment['username'])
        
        if key in cleaned_db_comments:
            for db_comment in cleaned_db_comments[key]:
                if xml_body == db_comment['cleaned_body']:
                    matched.append({
                        **xml_comment,
                        'original_body': xml_comment['body'],
                        'cleaned_body': xml_body,
                        'db_original_body': db_comment['body'],
                        'db_cleaned_body': db_comment['cleaned_body'],
                        'journal_id': db_comment.get('journal_id', 'unbekannt')
                    })
                    match_found = True
                    break
                    
        if not match_found:
            unmatched_xml.append(xml_comment)
    
    # Finde ungematchte DB-Kommentare
    print("Ermittle nicht gematchte DB-Kommentare...")
    unmatched_db = []
    matched_pairs = set((m['issue_key'], m['username'], m['cleaned_body']) for m in matched)
    
    for comments in cleaned_db_comments.values():
        for db_comment in comments:
            if (db_comment['issue_key'], db_comment['username'], db_comment['cleaned_body']) not in matched_pairs:
                unmatched_db.append(db_comment)
    
    print(f"Vergleich abgeschlossen. Gefunden: {len(matched)} Übereinstimmungen, "
          f"{len(unmatched_xml)} nur in XML, {len(unmatched_db)} nur in DB")
    
    return matched, unmatched_xml, unmatched_db

def write_results(results, output_file, issue_mapping):
    """Schreibt die Ergebnisse in eine Textdatei"""
    matched, unmatched_xml, unmatched_db = results
    
    try:
        os.makedirs(os.path.dirname(output_file), exist_ok=True)
        with open(output_file, 'w', encoding='utf-8') as f:
            # Zusammenfassung am Anfang
            f.write("Vergleich der Kommentare XML vs. Datenbank\n")
            f.write("========================================\n")
            f.write(f"Erstellt am: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
            
            f.write("ZUSAMMENFASSUNG:\n")
            f.write("===============\n")
            total_xml = len(matched) + len(unmatched_xml)
            total_db = len(matched) + len(unmatched_db)
            f.write(f"Gesamtanzahl Kommentare in XML: {total_xml}\n")
            f.write(f"Gesamtanzahl Kommentare in DB:  {total_db}\n")
            f.write(f"Übereinstimmende Kommentare:    {len(matched)}\n")
            f.write(f"Nur in XML gefunden:            {len(unmatched_xml)}\n")
            f.write(f"Nur in DB gefunden:             {len(unmatched_db)}\n")
            
            match_percentage = (len(matched) / total_xml * 100) if total_xml > 0 else 0
            f.write(f"Prozentsatz der Übereinstimmung: {match_percentage:.2f}%\n\n")
            f.write("=" * 50 + "\n\n")
            
            # Übereinstimmende Kommentare
            f.write("DETAILLIERTE AUFLISTUNG\n")
            f.write("======================\n\n")
            f.write("Übereinstimmende Kommentare:\n")
            f.write("===========================\n")
            for comment in matched:
                issue_id = issue_mapping.get(comment['issue_key'], 'nicht gefunden')
                f.write(f"Issue: {comment['issue_key']} (ID: {issue_id})\n")
                f.write(f"Autor: {comment['username']}\n")
                f.write(f"Erstellt am: {comment['created']}\n")
                f.write(f"Kommentar-ID: {comment['comment_id']}\n")
                f.write("-" * 50 + "\n")
            f.write(f"\nAnzahl übereinstimmender Kommentare: {len(matched)}\n\n")
            
            # Nur in XML gefundene Kommentare
            f.write("\nNur in XML gefundene Kommentare:\n")
            f.write("===============================\n")
            for comment in unmatched_xml:
                issue_id = issue_mapping.get(comment['issue_key'], 'nicht gefunden')
                f.write(f"Issue: {comment['issue_key']} (ID: {issue_id})\n")
                f.write(f"Autor: {comment['username']}\n")
                f.write(f"Erstellt am: {comment['created']}\n")
                f.write(f"Kommentar-ID: {comment['comment_id']}\n")
                f.write("Original Inhalt:\n")
                f.write(f"{comment['body']}\n")
                f.write("Bereinigter Inhalt:\n")
                f.write(f"{clean_comment_text(comment['body'])}\n")
                f.write("-" * 50 + "\n")
            f.write(f"\nAnzahl nur in XML: {len(unmatched_xml)}\n\n")
            
            # Nur in DB gefundene Kommentare
            f.write("\nNur in Datenbank gefundene Kommentare:\n")
            f.write("====================================\n")
            for comment in unmatched_db:
                issue_id = issue_mapping.get(comment['issue_key'], 'nicht gefunden')
                f.write(f"Issue: {comment['issue_key']} (ID: {issue_id})\n")
                f.write(f"Autor: {comment['username']}\n")
                f.write(f"Erstellt am: {comment['created']}\n")
                f.write("Inhalt:\n{}\n".format(comment['body'][:200] + "..." if len(comment['body']) > 200 else comment['body']))
                f.write("-" * 50 + "\n")
            f.write(f"\nAnzahl nur in DB: {len(unmatched_db)}\n")
            
        print(f"Ergebnisse wurden in {output_file} geschrieben")
            
    except Exception as e:
        print(f"Fehler beim Schreiben der Ergebnisse: {e}")

def main():
    try:
        xml_path = 'D:/project_comments.xml'
        base_dir = os.path.dirname(__file__)
        print(f"Base directory: {base_dir}")
        
        # Ensure output directory exists
        output_dir = os.path.join(base_dir, "output")
        os.makedirs(output_dir, exist_ok=True)
        print(f"Output directory created/verified: {output_dir}")
        
        csv_path = os.path.join(output_dir, "issue_mapping.csv")
        output_file = os.path.join(output_dir, "comments_comparison.txt")
        print(f"Output file will be: {output_file}")
        
        # Überprüfe, ob die XML-Datei existiert
        if not os.path.exists(xml_path):
            raise FileNotFoundError(f"XML-Datei nicht gefunden: {xml_path}")
        print(f"XML-Datei gefunden: {xml_path}")
        
        # Issue-Mapping laden
        print("Lade Issue-Mapping...")
        issue_mapping = load_issue_mapping(csv_path)
        print(f"Anzahl geladener Issue-Mappings: {len(issue_mapping)}")
        
        # XML-Kommentare laden
        print("Lese XML-Kommentare...")
        xml_comments = get_xml_comments(xml_path)
        print(f"Anzahl gelesener XML-Kommentare: {len(xml_comments)}")
        
        print("Verbinde mit Datenbank...")
        connection = pymysql.connect(**db_config)
        print("Datenbankverbindung hergestellt")
        
        try:
            # DB-Kommentare laden
            print("Lese Datenbank-Kommentare...")
            db_comments = get_db_comments(connection, issue_mapping)
            print(f"Anzahl gelesener DB-Kommentare: {len(db_comments)}")
            
            # Kommentare vergleichen
            print("Vergleiche Kommentare...")
            results = compare_comments(xml_comments, db_comments)
            print("Vergleich abgeschlossen")
            
            # Ergebnisse schreiben
            print(f"Schreibe Ergebnisse in: {output_file}")
            write_results(results, output_file, issue_mapping)
            
            if os.path.exists(output_file):
                print(f"Datei wurde erfolgreich erstellt: {output_file}")
                print(f"Dateigröße: {os.path.getsize(output_file)} Bytes")
            else:
                print(f"FEHLER: Datei wurde nicht erstellt: {output_file}")
            
        finally:
            connection.close()
            print("Datenbankverbindung geschlossen")
            
    except FileNotFoundError as e:
        error_msg = f"Datei nicht gefunden: {e}"
        print(error_msg)
        
    except Exception as e:
        error_msg = f"Ein Fehler ist aufgetreten: {str(e)}\n{traceback.format_exc()}"
        print(error_msg)
        
        # Fehler in Datei schreiben
        error_file = os.path.join(output_dir, "comments_comparison_error.txt")
        try:
            with open(error_file, 'w', encoding='utf-8') as f:
                f.write(f"Fehler beim Ausführen des Skripts:\n{error_msg}\n")
                f.write(f"Zeitpunkt: {datetime.now()}\n")
            print(f"Fehlerdetails wurden in {error_file} geschrieben")
        except Exception as write_error:
            print(f"Konnte Fehlerdatei nicht schreiben: {write_error}")

if __name__ == "__main__":
    main()