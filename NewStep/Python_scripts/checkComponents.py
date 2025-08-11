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

default_project_id = 2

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

def check_category_consistency(connection):
    """Überprüft die Konsistenz zwischen issues.category_id und issue_categories"""
    try:
        inconsistencies = []
        orphaned_categories = []
        unused_categories = []
        
        with connection.cursor() as cursor:
            # 1. Prüfe auf category_ids in issues, die nicht in issue_categories existieren
            sql_invalid_categories = """
                SELECT i.id as issue_id, i.category_id
                FROM issues i
                LEFT JOIN issue_categories ic ON i.category_id = ic.id
                WHERE i.category_id IS NOT NULL 
                AND ic.id IS NULL
                AND i.project_id = %s
            """
            cursor.execute(sql_invalid_categories, (default_project_id,))
            invalid_results = cursor.fetchall()
            for row in invalid_results:
                inconsistencies.append({
                    'issue_id': row['issue_id'],
                    'invalid_category_id': row['category_id']
                })
            
            # 2. Prüfe auf issue_categories, die keinem Issue zugeordnet sind
            sql_unused = """
                SELECT ic.id, ic.name
                FROM issue_categories ic
                LEFT JOIN issues i ON ic.id = i.category_id
                WHERE i.id IS NULL
                AND ic.project_id = %s
            """
            cursor.execute(sql_unused, (default_project_id,))
            unused_results = cursor.fetchall()
            for row in unused_results:
                unused_categories.append({
                    'category_id': row['id'],
                    'name': row['name']
                })
            
            # 3. Hole alle issues mit ihren Kategorien für den Report
            sql_all_issues = """
                SELECT 
                    i.id as issue_id,
                    i.subject,
                    i.category_id,
                    ic.name as category_name,
                    ic.project_id as category_project_id
                FROM issues i
                LEFT JOIN issue_categories ic ON i.category_id = ic.id
                WHERE i.project_id = %s
                AND i.category_id IS NOT NULL
            """
            cursor.execute(sql_all_issues, (default_project_id,))
            all_issues = cursor.fetchall()
            
            return {
                'inconsistencies': inconsistencies,
                'unused_categories': unused_categories,
                'all_issues': all_issues
            }
            
    except Exception as e:
        print(f"Fehler bei der Konsistenzprüfung: {e}")
        return None

def write_results(results, output_file):
    """Schreibt die Ergebnisse in eine Datei"""
    try:
        os.makedirs(os.path.dirname(output_file), exist_ok=True)
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write("Prüfung der Issue-Categories Konsistenz\n")
            f.write("=====================================\n")
            f.write(f"Erstellt am: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
            
            # 1. Inkonsistenzen
            f.write("\nGefundene Inkonsistenzen:\n")
            f.write("========================\n")
            if results['inconsistencies']:
                for item in results['inconsistencies']:
                    f.write(f"Issue ID: {item['issue_id']}, ")
                    f.write(f"Ungültige Category ID: {item['invalid_category_id']}\n")
            else:
                f.write("Keine Inkonsistenzen gefunden.\n")
            f.write(f"\nAnzahl Inkonsistenzen: {len(results['inconsistencies'])}\n")
            
            # 2. Ungenutzte Kategorien
            f.write("\nUngenutzte Kategorien:\n")
            f.write("====================\n")
            if results['unused_categories']:
                for cat in results['unused_categories']:
                    f.write(f"Category ID: {cat['category_id']}, ")
                    f.write(f"Name: {cat['name']}\n")
            else:
                f.write("Keine ungenutzten Kategorien gefunden.\n")
            f.write(f"\nAnzahl ungenutzter Kategorien: {len(results['unused_categories'])}\n")
            
            # 3. Übersicht aller Issues mit Kategorien
            f.write("\nÜbersicht aller Issues mit Kategorien:\n")
            f.write("==================================\n")
            if results['all_issues']:
                # Gruppiere nach Kategorien
                by_category = {}
                for issue in results['all_issues']:
                    cat_name = issue['category_name'] or 'Unbekannte Kategorie'
                    if cat_name not in by_category:
                        by_category[cat_name] = []
                    by_category[cat_name].append(issue)
                
                for cat_name, issues in sorted(by_category.items()):
                    f.write(f"\nKategorie: {cat_name}\n")
                    f.write("-" * (len(cat_name) + 11) + "\n")
                    for issue in issues:
                        f.write(f"Issue ID: {issue['issue_id']}, ")
                        f.write(f"Subject: {issue['subject']}\n")
                    f.write(f"Anzahl Issues in dieser Kategorie: {len(issues)}\n")
            else:
                f.write("Keine Issues mit Kategorien gefunden.\n")
            
            # Gesamtstatistik
            f.write("\nGesamtstatistik:\n")
            f.write("===============\n")
            f.write(f"Gesamtanzahl Issues mit Kategorien: {len(results['all_issues'])}\n")
            f.write(f"Anzahl Inkonsistenzen: {len(results['inconsistencies'])}\n")
            f.write(f"Anzahl ungenutzter Kategorien: {len(results['unused_categories'])}\n")
            
    except Exception as e:
        print(f"Fehler beim Schreiben der Ergebnisse: {e}")

def main():
    base_dir = os.path.dirname(__file__)
    output_dir = os.path.join(base_dir, "output")
    os.makedirs(output_dir, exist_ok=True)
    
    output_file = os.path.join(output_dir, "category_consistency_check.txt")
    
    try:
        print("Verbinde mit Datenbank...")
        connection = pymysql.connect(**db_config)
        
        try:
            # Führe Konsistenzprüfung durch
            print("Prüfe Kategorie-Konsistenz...")
            results = check_category_consistency(connection)
            
            if results:
                # Ergebnisse schreiben
                write_results(results, output_file)
                print(f"Ergebnisse wurden in {output_file} geschrieben")
            else:
                print("Keine Ergebnisse von der Konsistenzprüfung erhalten.")
            
        finally:
            connection.close()
            print("Datenbankverbindung geschlossen")
            
    except Exception as e:
        error_msg = f"Ein Fehler ist aufgetreten: {e}\n{traceback.format_exc()}"
        print(error_msg)
        
        # Fehler in Datei schreiben
        error_file = os.path.join(output_dir, "category_consistency_error.txt")
        try:
            with open(error_file, 'w', encoding='utf-8') as f:
                f.write(f"Fehler beim Ausführen des Skripts:\n{error_msg}\n")
                f.write(f"Zeitpunkt: {datetime.now()}\n")
            print(f"Fehlerdetails wurden in {error_file} geschrieben")
        except Exception as write_error:
            print(f"Konnte Fehlerdatei nicht schreiben: {write_error}")

if __name__ == "__main__":
    main()