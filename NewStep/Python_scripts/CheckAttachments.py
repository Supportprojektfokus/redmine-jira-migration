import xml.etree.ElementTree as ET
import pymysql
import os
import csv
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

def get_xml_attachments(xml_path):
    """Liest alle Attachments aus der XML-Datei"""
    tree = ET.parse(xml_path)
    root = tree.getroot()
    
    xml_attachments = {}
    
    for issue in root.findall('.//issue'):
        issue_key = issue.findtext('key', '').strip()
        attachments = []
        
        for attachment in issue.findall('./attachment/item'):
            filename = attachment.findtext('filename', '').strip()
            if filename:
                attachments.append(filename)
        
        if attachments:
            xml_attachments[issue_key] = attachments
            
    return xml_attachments

def get_db_attachments(connection):
    """Liest alle Attachments aus der Redmine-Datenbank"""
    try:
        with connection.cursor() as cursor:
            sql = """
                SELECT container_id, filename, disk_filename, disk_directory
                FROM attachments
                WHERE container_type = 'Issue'
            """
            cursor.execute(sql)
            results = cursor.fetchall()
            
            db_attachments = {}
            for row in results:
                container_id = row['container_id']
                if container_id not in db_attachments:
                    db_attachments[container_id] = []
                db_attachments[container_id].append({
                    'filename': row['filename'],
                    'disk_filename': row['disk_filename'],
                    'disk_directory': row['disk_directory']
                })
                
            return db_attachments
                
    except Exception as e:
        print(f"Fehler beim Lesen der Datenbank-Attachments: {e}")
        return {}

def get_issue_mapping(csv_path):
    """Liest das Issue-Mapping aus der CSV-Datei"""
    issue_mapping = {}
    reverse_mapping = {}
    try:
        with open(csv_path, 'r', encoding='utf-8') as csvfile:
            reader = csv.reader(csvfile, delimiter=';')
            next(reader)  # Header überspringen
            for row in reader:
                xml_key = row[0].strip()
                issue_id = int(row[1].strip())
                issue_mapping[xml_key] = issue_id
                reverse_mapping[issue_id] = xml_key
    except Exception as e:
        print(f"Fehler beim Lesen des Issue-Mappings: {e}")
    return issue_mapping, reverse_mapping

def compare_attachments(xml_attachments, db_attachments, issue_mapping, reverse_mapping):
    """Vergleicht die Attachments und gibt gematchte, nicht gematchte und falsche Verzeichnisse zurück"""
    matched = []
    unmatched = []
    wrong_directory = []
    
    for xml_key, xml_files in xml_attachments.items():
        issue_id = issue_mapping.get(xml_key)
        
        if issue_id:
            db_files = db_attachments.get(issue_id, [])
            
            for xml_filename in xml_files:
                match_found = False
                
                for db_file in db_files:
                    if xml_filename == db_file['filename']:
                        match_found = True
                        # Überprüfe, ob das disk_directory dem Issue-Key entspricht
                        if db_file['disk_directory'] != xml_key:
                            wrong_directory.append({
                                'issue_key': xml_key,
                                'issue_id': issue_id,
                                'filename': xml_filename,
                                'disk_filename': db_file['disk_filename'],
                                'expected_directory': xml_key,
                                'actual_directory': db_file['disk_directory']
                            })
                        else:
                            matched.append({
                                'issue_key': xml_key,
                                'issue_id': issue_id,
                                'xml_filename': xml_filename,
                                'disk_filename': db_file['disk_filename'],
                                'disk_directory': db_file['disk_directory']
                            })
                        break
                
                if not match_found:
                    unmatched.append({
                        'issue_key': xml_key,
                        'issue_id': issue_id,
                        'filename': xml_filename
                    })
    
    return matched, unmatched, wrong_directory

def write_results_to_file(matched, unmatched, wrong_directory, output_file):
    """Schreibt die Ergebnisse in eine Textdatei"""
    try:
        os.makedirs(os.path.dirname(output_file), exist_ok=True)
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write("Attachment Vergleich XML vs. Datenbank\n")
            f.write("=====================================\n")
            f.write(f"Erstellt am: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
            
            # Korrekt gematchte Attachments
            f.write("Korrekt gematchte Attachments:\n")
            f.write("============================\n")
            f.write("Issue-Key    | Issue-ID | XML Filename | Disk Filename | Disk Directory\n")
            f.write("-" * 100 + "\n")
            for item in matched:
                f.write(f"{item['issue_key']:<12} | {item['issue_id']:<8} | {item['xml_filename']:<12} | "
                       f"{item['disk_filename']:<13} | {item['disk_directory']}\n")
            f.write(f"\nAnzahl korrekt gematchter Attachments: {len(matched)}\n\n")
            
            # Attachments mit falschem Verzeichnis
            f.write("\nAttachments mit falschem Verzeichnis:\n")
            f.write("===================================\n")
            f.write("Issue-Key    | Issue-ID | Filename | Expected Directory | Actual Directory\n")
            f.write("-" * 100 + "\n")
            for item in wrong_directory:
                f.write(f"{item['issue_key']:<12} | {item['issue_id']:<8} | {item['filename']:<9} | "
                       f"{item['expected_directory']:<18} | {item['actual_directory']}\n")
            f.write(f"\nAnzahl Attachments mit falschem Verzeichnis: {len(wrong_directory)}\n\n")
            
            # Nicht gematchte Attachments
            f.write("\nNicht gematchte Attachments aus XML:\n")
            f.write("=================================\n")
            f.write("Issue-Key    | Issue-ID | Filename\n")
            f.write("-" * 60 + "\n")
            for item in unmatched:
                f.write(f"{item['issue_key']:<12} | {item['issue_id']:<8} | {item['filename']}\n")
            f.write(f"\nAnzahl nicht gematchter Attachments: {len(unmatched)}\n")
            
        print(f"Ergebnisse wurden in {output_file} geschrieben")
            
    except Exception as e:
        print(f"Fehler beim Schreiben der Ergebnisse: {e}")

def main():
    xml_path = 'D:/ULTRASAT.xml'
    base_dir = os.path.dirname(__file__)
    csv_path = os.path.join(base_dir, "output", "issue_mapping.csv")
    output_file = os.path.join(base_dir, "output", "attachment_matching_db_xml.txt")
    
    try:
        print("Lese XML Attachments...")
        xml_attachments = get_xml_attachments(xml_path)
        
        print("Lade Issue Mapping...")
        issue_mapping, reverse_mapping = get_issue_mapping(csv_path)
        
        print("Verbinde mit Datenbank...")
        connection = pymysql.connect(**db_config)
        
        try:
            print("Lese Datenbank Attachments...")
            db_attachments = get_db_attachments(connection)
            
            print("\nVergleiche Attachments...")
            matched, unmatched, wrong_directory = compare_attachments(
                xml_attachments, db_attachments, issue_mapping, reverse_mapping
            )
            
            write_results_to_file(matched, unmatched, wrong_directory, output_file)
            
        finally:
            connection.close()
            print("\nDatenbankverbindung geschlossen")
            
    except Exception as e:
        print(f"Ein Fehler ist aufgetreten: {e}")

if __name__ == "__main__":
    main()