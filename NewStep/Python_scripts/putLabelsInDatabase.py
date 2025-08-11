import xml.etree.ElementTree as ET
import pymysql
import os
from datetime import datetime

db_config = {
    'host': 'localhost',
    'user': 'redmine',
    'password': 'admin',
    'database': 'redmine',
    'port': 3307,
    'charset': 'utf8mb4',
    'cursorclass': pymysql.cursors.DictCursor
}

base_dir = os.path.dirname(__file__)
output_log_path = os.path.join(base_dir, "output", "putLabelsInDatabase.txt")

def log_message(message, output_path):
    """Schreibt Meldungen sowohl in die Konsole als auch in eine Datei"""
    print(message)
    try:
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        with open(output_path, 'a', encoding='utf-8') as f:
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            f.write(f"[{timestamp}] {message}\n")
    except Exception as e:
        print(f"Fehler beim Schreiben ins Log: {e}")

def import_labels_to_db(xml_path, db_config):
    try:
        # XML einlesen und Labels sammeln
        log_message(f"Starte Import von XML-Datei: {xml_path}", output_log_path)
        tree = ET.parse(xml_path)
        root = tree.getroot()
        unique_labels = set()
        
        # Labels korrekt aus der XML-Datei extrahieren
        for labels_elem in root.findall('.//labels'):
            for label_item in labels_elem.findall('./item'):
                if label_item.text:
                    unique_labels.add(label_item.text.strip())
        
        log_message(f"Gesamtanzahl gelesener Labels: {len(unique_labels)}", output_log_path)
        log_message("Gelesene Labels:", output_log_path)
        for label in sorted(unique_labels):
            log_message(f"  - {label}", output_log_path)
        
        # Mit Datenbank verbinden und Labels einfügen
        connection = pymysql.connect(**db_config)
        with connection.cursor() as cursor:
            # Existierende Tags abrufen
            cursor.execute("SELECT name FROM tags")
            existing_tags = {row['name'] for row in cursor.fetchall()}
            log_message(f"Existierende Tags in der Datenbank: {len(existing_tags)}", output_log_path)
            
            # Neue Tags identifizieren und einfügen
            new_tags = []
            skipped_tags = []
            for label in unique_labels:
                if label not in existing_tags:
                    new_tags.append(label)
                    sql = "INSERT INTO tags (name) VALUES (%s)"
                    cursor.execute(sql, (label,))
                else:
                    skipped_tags.append(label)
            
            connection.commit()
            
            # Statistiken und Details loggen
            log_message("\nStatistik:", output_log_path)
            log_message(f"Gesamtanzahl gelesener Labels: {len(unique_labels)}", output_log_path)
            log_message(f"Anzahl neu eingefügter Labels: {len(new_tags)}", output_log_path)
            log_message(f"Anzahl übersprungener Labels (bereits vorhanden): {len(skipped_tags)}", output_log_path)
            
            if new_tags:
                log_message("\nNeu eingefügte Labels:", output_log_path)
                for label in sorted(new_tags):
                    log_message(f"  + {label}", output_log_path)
            
            if skipped_tags:
                log_message("\nÜbersprungene Labels (bereits in der Datenbank vorhanden):", output_log_path)
                for label in sorted(skipped_tags):
                    log_message(f"  = {label}", output_log_path)
            
            log_message("\nImport erfolgreich abgeschlossen", output_log_path)
            
    except Exception as e:
        error_message = f"Fehler beim Import: {e}"
        log_message(error_message, output_log_path)
        if 'connection' in locals():
            connection.rollback()
    finally:
        if 'connection' in locals():
            connection.close()
            log_message("Datenbankverbindung geschlossen", output_log_path)

# Aufruf
xml_path = 'D:/ULTRASAT.xml'
import_labels_to_db(xml_path, db_config)