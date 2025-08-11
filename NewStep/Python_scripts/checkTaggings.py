import xml.etree.ElementTree as ET
import pymysql
import os
import csv
from datetime import datetime
import traceback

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

def load_issue_mapping(csv_path):
    """Lädt das Issue-Mapping aus der CSV-Datei"""
    mapping = {}
    try:
        with open(csv_path, 'r', encoding='utf-8') as csvfile:
            reader = csv.reader(csvfile, delimiter=';')
            next(reader)  # Header überspringen
            for row in reader:
                xml_key = row[0].strip()
                issue_id = int(row[1].strip())
                mapping[xml_key] = issue_id
    except Exception as e:
        print(f"Fehler beim Lesen des Issue-Mappings: {e}")
    return mapping

def get_xml_labels(xml_path):
    """Extrahiert die Label-Informationen aus der XML"""
    tree = ET.parse(xml_path)
    root = tree.getroot()
    xml_labels = {}
    
    for issue in root.findall('.//issue'):
        issue_key = issue.findtext('key', '').strip()
        labels = []
        labels_elem = issue.find('./labels')
        if labels_elem is not None:
            for item in labels_elem.findall('item'):
                if item.text:
                    label = item.text.strip()
                    if label:  # Nur nicht-leere Labels hinzufügen
                        labels.append(label)
        xml_labels[issue_key] = labels
    
    return xml_labels

def get_db_taggings(connection, issue_mapping):
    """Holt die Tagging-Informationen aus der Datenbank"""
    db_taggings = {}
    try:
        # Erstelle ein umgekehrtes Mapping (issue_id -> xml_key)
        reverse_mapping = {v: k for k, v in issue_mapping.items()}
        
        with connection.cursor() as cursor:
            sql = """
                SELECT 
                    i.id as issue_id,
                    t.name as tag_name,
                    t.id as tag_id,
                    tg.id as tagging_id,
                    tg.created_at
                FROM issues i
                LEFT JOIN taggings tg ON i.id = tg.taggable_id AND tg.taggable_type = 'Issue'
                LEFT JOIN tags t ON tg.tag_id = t.id
                WHERE i.id IN (%s)
                ORDER BY i.id, t.name
            """
            # Formatiere die SQL-Query mit der korrekten Anzahl von Platzhaltern
            placeholders = ', '.join(['%s'] * len(issue_mapping))
            formatted_sql = sql % placeholders
            
            # Führe die Query aus
            cursor.execute(formatted_sql, list(issue_mapping.values()))
            results = cursor.fetchall()
            
            # Gruppiere die Ergebnisse nach Issue
            for row in results:
                issue_id = row['issue_id']
                if issue_id in reverse_mapping:
                    xml_key = reverse_mapping[issue_id]
                    if xml_key not in db_taggings:
                        db_taggings[xml_key] = []
                    if row['tag_name']:  # Nur wenn ein Tag existiert
                        db_taggings[xml_key].append({
                            'name': row['tag_name'],
                            'tag_id': row['tag_id'],
                            'tagging_id': row['tagging_id'],
                            'created_at': row['created_at']
                        })
            
        return db_taggings
    except Exception as e:
        print(f"Fehler beim Lesen der Datenbank-Taggings: {e}")
        return {}

def compare_taggings(xml_labels, db_taggings):
    """Vergleicht die Labels/Taggings zwischen XML und Datenbank"""
    differences = {
        'missing_in_db': [],      # Labels die in XML aber nicht in DB sind
        'missing_in_xml': [],     # Labels die in DB aber nicht in XML sind
        'complete_matches': [],    # Vollständige Übereinstimmungen
        'partial_matches': []      # Teilweise Übereinstimmungen
    }
    
    # Alle XML-Keys durchgehen
    for xml_key, xml_label_list in xml_labels.items():
        xml_label_set = set(xml_label_list)
        db_label_set = set()
        
        # Hole die entsprechenden DB-Labels wenn vorhanden
        if xml_key in db_taggings:
            db_label_set = set(tag['name'] for tag in db_taggings[xml_key])
        
        # Vergleiche die Sets
        if xml_label_set == db_label_set:
            if xml_label_set:  # Nur wenn es überhaupt Labels gibt
                differences['complete_matches'].append({
                    'key': xml_key,
                    'labels': sorted(list(xml_label_set))
                })
        else:
            # Fehlende Labels in DB
            missing_in_db = xml_label_set - db_label_set
            if missing_in_db:
                differences['missing_in_db'].append({
                    'key': xml_key,
                    'labels': sorted(list(missing_in_db))
                })
            
            # Fehlende Labels in XML
            missing_in_xml = db_label_set - xml_label_set
            if missing_in_xml:
                differences['missing_in_xml'].append({
                    'key': xml_key,
                    'labels': sorted(list(missing_in_xml))
                })
            
            # Wenn es sowohl gemeinsame als auch unterschiedliche Labels gibt
            common_labels = xml_label_set & db_label_set
            if common_labels:
                differences['partial_matches'].append({
                    'key': xml_key,
                    'common_labels': sorted(list(common_labels)),
                    'only_in_xml': sorted(list(missing_in_db)),
                    'only_in_db': sorted(list(missing_in_xml))
                })
    
    return differences

def write_results(differences, output_file):
    """Schreibt die Ergebnisse in eine Datei"""
    try:
        os.makedirs(os.path.dirname(output_file), exist_ok=True)
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write("Vergleich der Labels/Taggings zwischen XML und Datenbank\n")
            f.write("================================================\n")
            f.write(f"Erstellt am: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
            
            # Vollständige Übereinstimmungen
            f.write("\nVollständige Übereinstimmungen:\n")
            f.write("============================\n")
            for match in differences['complete_matches']:
                f.write(f"Issue: {match['key']}\n")
                f.write(f"  Labels: {', '.join(match['labels'])}\n")
            f.write(f"\nAnzahl vollständiger Übereinstimmungen: {len(differences['complete_matches'])}\n")
            
            # Fehlende Labels in der Datenbank
            f.write("\nIn XML vorhandene aber in DB fehlende Labels:\n")
            f.write("=========================================\n")
            for missing in differences['missing_in_db']:
                f.write(f"Issue: {missing['key']}\n")
                f.write(f"  Fehlende Labels: {', '.join(missing['labels'])}\n")
            f.write(f"\nAnzahl Issues mit fehlenden DB-Labels: {len(differences['missing_in_db'])}\n")
            
            # Fehlende Labels in XML
            f.write("\nIn DB vorhandene aber in XML fehlende Labels:\n")
            f.write("=========================================\n")
            for missing in differences['missing_in_xml']:
                f.write(f"Issue: {missing['key']}\n")
                f.write(f"  Fehlende Labels: {', '.join(missing['labels'])}\n")
            f.write(f"\nAnzahl Issues mit fehlenden XML-Labels: {len(differences['missing_in_xml'])}\n")
            
            # Teilweise Übereinstimmungen
            f.write("\nTeilweise Übereinstimmungen:\n")
            f.write("==========================\n")
            for partial in differences['partial_matches']:
                f.write(f"Issue: {partial['key']}\n")
                f.write(f"  Gemeinsame Labels: {', '.join(partial['common_labels'])}\n")
                f.write(f"  Nur in XML: {', '.join(partial['only_in_xml'])}\n")
                f.write(f"  Nur in DB: {', '.join(partial['only_in_db'])}\n")
            f.write(f"\nAnzahl teilweiser Übereinstimmungen: {len(differences['partial_matches'])}\n")
            
    except Exception as e:
        print(f"Fehler beim Schreiben der Ergebnisse: {e}")

def main():
    xml_path = 'D:/ULTRASAT.xml'
    base_dir = os.path.dirname(__file__)
    output_dir = os.path.join(base_dir, "output")
    os.makedirs(output_dir, exist_ok=True)
    
    csv_path = os.path.join(output_dir, "issue_mapping.csv")
    output_file = os.path.join(output_dir, "taggings_comparison.txt")
    
    try:
        # Issue-Mapping laden
        print("Lade Issue-Mapping...")
        issue_mapping = load_issue_mapping(csv_path)
        
        # XML-Labels laden
        print("Lese XML-Labels...")
        xml_labels = get_xml_labels(xml_path)
        
        print("Verbinde mit Datenbank...")
        connection = pymysql.connect(**db_config)
        
        try:
            # DB-Taggings laden
            print("Lese Datenbank-Taggings...")
            db_taggings = get_db_taggings(connection, issue_mapping)
            
            # Taggings vergleichen
            print("Vergleiche Taggings...")
            differences = compare_taggings(xml_labels, db_taggings)
            
            # Ergebnisse schreiben
            write_results(differences, output_file)
            print(f"Ergebnisse wurden in {output_file} geschrieben")
            
        finally:
            connection.close()
            print("Datenbankverbindung geschlossen")
            
    except Exception as e:
        error_msg = f"Ein Fehler ist aufgetreten: {e}\n{traceback.format_exc()}"
        print(error_msg)
        
        # Fehler in Datei schreiben
        error_file = os.path.join(output_dir, "taggings_comparison_error.txt")
        try:
            with open(error_file, 'w', encoding='utf-8') as f:
                f.write(f"Fehler beim Ausführen des Skripts:\n{error_msg}\n")
                f.write(f"Zeitpunkt: {datetime.now()}\n")
            print(f"Fehlerdetails wurden in {error_file} geschrieben")
        except Exception as write_error:
            print(f"Konnte Fehlerdatei nicht schreiben: {write_error}")

if __name__ == "__main__":
    main()