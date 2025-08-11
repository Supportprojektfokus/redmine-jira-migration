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

def get_relation_type(xml_type):
    if not xml_type:
        return 'relates'
    
    processed_type = xml_type.strip()
    
    relation_mapping = {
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
    
    if processed_type in relation_mapping:
        return relation_mapping[processed_type]
    
    lower_type = processed_type.lower()
    if lower_type in relation_mapping:
        return relation_mapping[lower_type]
    
    return 'relates'

def check_existing_relations(connection, xml_relation, issue_mapping):
    try:
        from_id = issue_mapping.get(xml_relation['from_key'])
        to_id = issue_mapping.get(xml_relation['to_key'])
        
        if not from_id or not to_id:
            return None
            
        with connection.cursor() as cursor:
            sql = """
                SELECT relation_type 
                FROM issue_relations 
                WHERE (issue_from_id = %s AND issue_to_id = %s)
                   OR (issue_from_id = %s AND issue_to_id = %s)
            """
            cursor.execute(sql, (from_id, to_id, to_id, from_id))
            result = cursor.fetchone()
            
            if result:
                return result['relation_type']
            return None
                
    except Exception as e:
        print(f"Fehler bei der Beziehungsprüfung: {e}")
        return None

def get_xml_relations(xml_path):
    tree = ET.parse(xml_path)
    root = tree.getroot()
    
    xml_relations = []
    parent_child_relations = []
    
    for issue in root.findall('.//issue'):
        issue_key = issue.findtext('key', '').strip()
        
        # Normale Links
        for link in issue.findall('./issuelinks/item'):
            type_data = eval(link.findtext('type', '{}'))
            outward_issue = eval(link.findtext('outwardIssue', '{}'))
            
            if type_data and outward_issue:
                xml_relations.append({
                    'from_key': issue_key,
                    'to_key': outward_issue.get('key', ''),
                    'relation_type': get_relation_type(type_data.get('name', ''))
                })
        
        # Parent/Child Beziehungen
        subtasks = issue.find('./subtasks')
        if subtasks is not None:
            for subtask in subtasks.findall('./item'):
                subtask_key = subtask.findtext('key', '').strip()
                if subtask_key:
                    parent_child_relations.append({
                        'parent_key': issue_key,
                        'child_key': subtask_key
                    })
    
    return xml_relations, parent_child_relations

def get_db_relations(connection, issue_mapping):
    try:
        reverse_mapping = {v: k for k, v in issue_mapping.items()}
        db_relations = []
        
        with connection.cursor() as cursor:
            sql = """
                SELECT issue_from_id, issue_to_id, relation_type
                FROM issue_relations
            """
            cursor.execute(sql)
            results = cursor.fetchall()
            
            for row in results:
                from_key = reverse_mapping.get(row['issue_from_id'])
                to_key = reverse_mapping.get(row['issue_to_id'])
                if from_key and to_key:
                    db_relations.append({
                        'from_key': from_key,
                        'to_key': to_key,
                        'relation_type': row['relation_type']
                    })
                    
        return db_relations
                
    except Exception as e:
        print(f"Fehler beim Lesen der Datenbank-Beziehungen: {e}")
        return []

def load_issue_mapping(csv_path):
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

def compare_relations(xml_relations, parent_child_relations, db_relations):
    matched = []
    unmatched_xml = []
    unmatched_db = []
    
    # Normale Beziehungen vergleichen
    for xml_rel in xml_relations:
        match_found = False
        for db_rel in db_relations:
            if (xml_rel['from_key'] == db_rel['from_key'] and 
                xml_rel['to_key'] == db_rel['to_key'] and 
                xml_rel['relation_type'] == db_rel['relation_type']):
                matched.append(xml_rel)
                match_found = True
                break
        if not match_found:
            unmatched_xml.append(xml_rel)
    
    # Nicht gefundene DB-Beziehungen identifizieren
    for db_rel in db_relations:
        match_found = False
        for xml_rel in matched:
            if (db_rel['from_key'] == xml_rel['from_key'] and 
                db_rel['to_key'] == xml_rel['to_key'] and 
                db_rel['relation_type'] == xml_rel['relation_type']):
                match_found = True
                break
        if not match_found:
            unmatched_db.append(db_rel)
    
    return matched, unmatched_xml, unmatched_db, parent_child_relations

def write_results(results, output_file, issue_mapping, connection):
    matched, unmatched_xml, unmatched_db, parent_child = results
    
    try:
        os.makedirs(os.path.dirname(output_file), exist_ok=True)
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write("Vergleich der Issue-Beziehungen XML vs. Datenbank\n")
            f.write("=============================================\n")
            f.write(f"Erstellt am: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
            
            # Übereinstimmende Beziehungen
            f.write("Übereinstimmende Beziehungen:\n")
            f.write("============================\n")
            for rel in matched:
                from_id = issue_mapping.get(rel['from_key'], 'nicht gefunden')
                to_id = issue_mapping.get(rel['to_key'], 'nicht gefunden')
                f.write(f"Von: {rel['from_key']} (issue-id: {from_id}) -> Nach: {rel['to_key']} (issue-id: {to_id}) (Typ: {rel['relation_type']})\n")
            f.write(f"\nAnzahl übereinstimmender Beziehungen: {len(matched)}\n\n")
            
            # Nur in XML gefundene Beziehungen
            f.write("\nNur in XML gefundene Beziehungen:\n")
            f.write("================================\n")
            for rel in unmatched_xml:
                from_id = issue_mapping.get(rel['from_key'], 'nicht gefunden')
                to_id = issue_mapping.get(rel['to_key'], 'nicht gefunden')
                
                # Prüfe, ob die Beziehung in anderer Form existiert
                existing_type = check_existing_relations(connection, rel, issue_mapping)
                
                f.write(f"Von: {rel['from_key']} (issue-id: {from_id}) -> Nach: {rel['to_key']} (issue-id: {to_id}) "
                       f"(Typ: {rel['relation_type']})")
                       
                if existing_type:
                    f.write(f" [HINWEIS: Beziehung existiert bereits mit Typ: {existing_type}]\n")
                else:
                    f.write("\n")
            f.write(f"\nAnzahl nur in XML: {len(unmatched_xml)}\n\n")
            
            # Nur in DB gefundene Beziehungen
            f.write("\nNur in Datenbank gefundene Beziehungen:\n")
            f.write("=====================================\n")
            for rel in unmatched_db:
                from_id = issue_mapping.get(rel['from_key'], 'nicht gefunden')
                to_id = issue_mapping.get(rel['to_key'], 'nicht gefunden')
                f.write(f"Von: {rel['from_key']} (issue-id: {from_id}) -> Nach: {rel['to_key']} (issue-id: {to_id}) (Typ: {rel['relation_type']})\n")
            f.write(f"\nAnzahl nur in DB: {len(unmatched_db)}\n\n")
            
            # Parent/Child Beziehungen
            f.write("\nParent/Child Beziehungen aus XML:\n")
            f.write("================================\n")
            for rel in parent_child:
                parent_id = issue_mapping.get(rel['parent_key'], 'nicht gefunden')
                child_id = issue_mapping.get(rel['child_key'], 'nicht gefunden')
                f.write(f"Parent: {rel['parent_key']} (issue-id: {parent_id}) -> Child: {rel['child_key']} (issue-id: {child_id})\n")
            f.write(f"\nAnzahl Parent/Child Beziehungen: {len(parent_child)}\n")
            
        print(f"Ergebnisse wurden in {output_file} geschrieben")
            
    except Exception as e:
        print(f"Fehler beim Schreiben der Ergebnisse: {e}")

def main():
    xml_path = 'D:/ULTRASAT.xml'
    base_dir = os.path.dirname(__file__)
    print(f"Base directory: {base_dir}")
    
    # Ensure output directory exists
    output_dir = os.path.join(base_dir, "output")
    os.makedirs(output_dir, exist_ok=True)
    print(f"Output directory created/verified: {output_dir}")
    
    csv_path = os.path.join(output_dir, "issue_mapping.csv")
    output_file = os.path.join(output_dir, "issue_relations_comparison.txt")
    print(f"Output file will be: {output_file}")
    
    try:
        # Issue-Mapping laden
        print("Lade Issue-Mapping...")
        issue_mapping = load_issue_mapping(csv_path)
        
        # XML-Beziehungen laden
        print("Lese XML-Beziehungen...")
        xml_relations, parent_child_relations = get_xml_relations(xml_path)
        
        print("Verbinde mit Datenbank...")
        connection = pymysql.connect(**db_config)
        
        try:
            # DB-Beziehungen laden
            print("Lese Datenbank-Beziehungen...")
            db_relations = get_db_relations(connection, issue_mapping)
            
            # Beziehungen vergleichen
            print("Vergleiche Beziehungen...")
            results = compare_relations(xml_relations, parent_child_relations, db_relations)
            
            # Ergebnisse schreiben
            write_results(results, output_file, issue_mapping, connection)
            
        finally:
            connection.close()
            print("Datenbankverbindung geschlossen")
            
    except Exception as e:
        error_msg = f"Ein Fehler ist aufgetreten: {e}\n{traceback.format_exc()}"
        print(error_msg)
        
        # Fehler in Datei schreiben
        error_file = os.path.join(output_dir, "issue_relations_error.txt")
        try:
            with open(error_file, 'w', encoding='utf-8') as f:
                f.write(f"Fehler beim Ausführen des Skripts:\n{error_msg}\n")
                f.write(f"Zeitpunkt: {datetime.now()}\n")
            print(f"Fehlerdetails wurden in {error_file} geschrieben")
        except Exception as write_error:
            print(f"Konnte Fehlerdatei nicht schreiben: {write_error}")

if __name__ == "__main__":
    main()