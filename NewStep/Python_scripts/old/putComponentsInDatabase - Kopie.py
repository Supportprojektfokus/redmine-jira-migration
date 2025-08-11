import xml.etree.ElementTree as ET
import pymysql
import os
import json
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

base_dir = os.path.dirname(__file__)
output_log_path = os.path.join(base_dir, "output", "putComponentsInDatabase.txt")

# Projektkonfiguration
default_project_id = 2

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

def import_components_to_db(xml_path, db_config):
    try:
        log_message(f"Starte Import von XML-Datei: {xml_path}", output_log_path)
        tree = ET.parse(xml_path)
        root = tree.getroot()
        unique_components = set()
        
        # Components aus XML extrahieren
        for components_elem in root.findall('.//components'):
            if components_elem.text:
                try:
                    # Versuche zuerst als JSON-Array zu parsen
                    cleaned_text = components_elem.text.strip().replace("'", '"')
                    components_array = json.loads(cleaned_text)
                    if isinstance(components_array, list):
                        for comp in components_array:
                            if comp.strip():
                                # Länge auf 60 Zeichen begrenzen
                                unique_components.add(comp.strip()[:60])
                except json.JSONDecodeError:
                    # Falls kein JSON, behandle als kommagetrennten String
                    components = components_elem.text.split(',')
                    for comp in components:
                        if comp.strip():
                            # Länge auf 60 Zeichen begrenzen
                            unique_components.add(comp.strip()[:60])
        
        log_message(f"Gesamtanzahl gelesener Components: {len(unique_components)}", output_log_path)
        log_message("Gelesene Components:", output_log_path)
        for component in sorted(unique_components):
            log_message(f"  - {component}", output_log_path)

        # Datenbankverbindung und Import
        connection = pymysql.connect(**db_config)
        with connection.cursor() as cursor:
            cursor.execute("""
                SELECT name 
                FROM issue_categories 
                WHERE project_id = %s
            """, (default_project_id,))
            existing_components = {row['name'] for row in cursor.fetchall()}
            
            # Neue Components einfügen
            new_components = []
            skipped_components = []
            for component in unique_components:
                if component not in existing_components:
                    new_components.append(component)
                    sql = """
                        INSERT INTO issue_categories 
                        (project_id, name) 
                        VALUES (%s, %s)
                    """
                    cursor.execute(sql, (default_project_id, component))
                else:
                    skipped_components.append(component)
            
            connection.commit()
            
            # Statistiken loggen
            log_message("\nStatistik:", output_log_path)
            log_message(f"Gesamtanzahl gelesener Components: {len(unique_components)}", output_log_path)
            log_message(f"Anzahl neu eingefügter Components: {len(new_components)}", output_log_path)
            log_message(f"Anzahl übersprungener Components: {len(skipped_components)}", output_log_path)
            
            if new_components:
                log_message("\nNeu eingefügte Components:", output_log_path)
                for component in sorted(new_components):
                    log_message(f"  + {component}", output_log_path)
            
            if skipped_components:
                log_message("\nÜbersprungene Components:", output_log_path)
                for component in sorted(skipped_components):
                    log_message(f"  = {component}", output_log_path)
            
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


if __name__ == "__main__":
   xml_path = 'D:/ULTRASAT.xml'
   import_components_to_db(xml_path, db_config)