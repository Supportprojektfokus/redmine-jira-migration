import csv
import re

# Pfad der Quelldatei und Ziel-CSV-Datei
source_file_path = r"C:\Users\Heribert\Redmine_Desy\redmine-data\entities.xml"
output_csv_path = r"C:\Users\Heribert\Redmine_Desy\non_issue_projects.csv"

# Öffnen der Quelldatei und Lesen des Inhalts
with open(source_file_path, 'r', encoding='utf-8') as file:
    content = file.read()

# Muster, um Tags zu erfassen, die project="13504" enthalten und nicht mit <Issue beginnen
pattern = re.compile(
    r'(<(?!Issue)[^>]+project="13504"[^>]*>)',
    re.DOTALL
)

matches = pattern.findall(content)

# Öffnen der Zieldatei im Schreibmodus, UTF-8-BOM Kodierung verwenden
with open(output_csv_path, 'w', newline='', encoding='utf-8-sig') as csv_file:
    writer = csv.writer(csv_file, delimiter=';')
    
    # Für jede Übereinstimmung, die gefundene Zeile in die CSV-Datei schreiben
    for match in matches:
        # Match sollte das gesamte Tag beinhalten, daher extrahieren wir nur den Inhalt
        writer.writerow([match])

print(f"Daten wurden erfolgreich in die CSV-Datei {output_csv_path} geschrieben.")
