import csv
import re

# Pfad der Quelldatei und Ziel-CSV-Datei
source_file_path = r"C:\Users\Heribert\Redmine_Desy\project.txt"
output_csv_path = r"C:\Users\Heribert\Redmine_Desy\projects.csv"

# Öffnen der Quelldatei
with open(source_file_path, 'r', encoding='utf-8') as file:
    # Öffnen der Zieldatei im Schreibmodus, UTF-8-BOM Kodierung verwenden
    with open(output_csv_path, 'w', newline='', encoding='utf-8-sig') as csv_file:
        # CSV-Writer erstellen, Semikolon als Trennzeichen verwenden
        writer = csv.writer(csv_file, delimiter=';')
        # CSV-Kopfzeile schreiben
        writer.writerow(['id', 'name', 'key', 'description'])
        
        # Jede Zeile in der Quelldatei durchgehen
        for line in file:
            # Daten extrahieren mit Regular Expression für jeden Parameter unabhängig
            id_match = re.search(r'id="([^"]*)"', line)
            name_match = re.search(r'name="([^"]*)"', line)
            key_match = re.search(r'key="([^"]*)"', line)
            description_match = re.search(r'description="([^"]*)"', line)
            
            if id_match and name_match and key_match and description_match:
                # Extrahierte Daten in die CSV-Datei schreiben
                writer.writerow([
                    id_match.group(1),
                    name_match.group(1),
                    key_match.group(1),
                    description_match.group(1)
                ])

print("Daten wurden erfolgreich in die CSV-Datei geschrieben.")
