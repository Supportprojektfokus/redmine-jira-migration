import csv
import re

# Pfad der Quelldatei und Ziel-CSV-Datei
source_file_path = r"C:\Users\Heribert\Redmine_Desy\redmine-data\entities.xml"
output_csv_path = r"C:\Users\Heribert\Redmine_Desy\issues.csv"

# Öffnen der Quelldatei und Lesen des Inhalts
with open(source_file_path, 'r', encoding='utf-8') as file:
    content = file.read()

# Muster, das sowohl selbstschließende als auch nicht selbstschließende <Issue> Tags erfasst
pattern = re.compile(
    r'<Issue(?:(?!/>).)*?project="13504"(?:(?!/>).)*?(?:/>|</Issue>)', 
    re.DOTALL
)

matches = pattern.findall(content)

# Öffnen der Zieldatei im Schreibmodus, UTF-8-BOM Kodierung verwenden
with open(output_csv_path, 'w', newline='', encoding='utf-8-sig') as csv_file:
    writer = csv.writer(csv_file, delimiter=';')
    # CSV-Kopfzeile schreiben mit den Parametern
    writer.writerow(['id', 'key', 'number', 'project', 'reporter', 'assignee', 'creator', 'summary', 'description', 'priority', 'resolution', 'status', 'created', 'updated', 'resolutiondate', 'votes', 'watches', 'workflowId', 'security'])
    
    # Muster zum Extrahieren der einzelnen Parameter aus einem Issue
    param_pattern = re.compile(r'(\w+)="([^"]*)"|<description>(.*?)</description>', re.DOTALL)
    
    # Für jede Übereinstimmung, Daten in die CSV-Datei schreiben
    for match in matches:
        # Ein Wörterbuch für die Parameter eines Issues
        issue_data = {}
        # Alle Parameter des aktuellen Issues extrahieren
        params = param_pattern.findall(match)
        for param in params:
            if param[0]:  # Wenn es sich um ein normales Attribut handelt
                issue_data[param[0]] = param[1]
            else:  # Wenn es sich um eine Beschreibung handelt
                issue_data['description'] = param[2].strip()
        
        # Die extrahierten Werte in die CSV schreiben
        writer.writerow([issue_data.get(param, '') for param in ['id', 'key', 'number', 'project', 'reporter', 'assignee', 'creator', 'summary', 'description', 'priority', 'resolution', 'status', 'created', 'updated', 'resolutiondate', 'votes', 'watches', 'workflowId', 'security']])

print("Daten wurden erfolgreich in die CSV-Datei geschrieben.")
