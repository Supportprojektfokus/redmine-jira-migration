import xml.etree.ElementTree as ET
import os
import csv
from io import StringIO

def analyze_issue_attachments(xml_path, csv_path):
    try:
        # CSV-Datei direkt einlesen
        issue_mapping = {}
        with open(csv_path, 'r', encoding='utf-8') as csvfile:
            # CSV-Reader mit Semikolon als Trennzeichen
            csvreader = csv.reader(csvfile, delimiter=';')
            next(csvreader)  # Header überspringen
            for row in csvreader:
                if len(row) >= 2:  # Prüfen ob die Zeile Key und ID enthält
                    key = row[0].strip()
                    id_val = row[1].strip()
                    issue_mapping[key] = id_val

        # XML-Datei mit den Issues einlesen und parsen
        tree = ET.parse(xml_path)
        root = tree.getroot()
        
        # Dictionary für Ergebnisse
        issue_attachments = {}
        
        # Alle Issues durchgehen
        for issue in root.findall('.//issue'):
            # Key des Issues finden
            key = issue.find('key')
            if key is None:
                continue
                
            # Attachments für dieses Issue zählen
            attachments = issue.findall('.//attachment/item')
            if attachments:  # Nur Issues mit Attachments berücksichtigen
                issue_attachments[key.text] = len(attachments)
        
        # Sortierte Ausgabe nach Issue-Nummer
        print("Issues mit Attachments:")
        print("Issue-Key                     | Anzahl Attachments")
        print("-" * 50)
        
        # Sortierung nach der Nummer im ULTRASAT-Key
        sorted_keys = sorted(issue_attachments.keys(), 
                           key=lambda x: int(x.split('-')[1]))
        
        for key in sorted_keys:
            issue_id = issue_mapping.get(key, "N/A")
            print(f"{key} (issue-id: {issue_id}){' '*(20-len(key))} | {issue_attachments[key]:>5} Attachments")
        
        # Gesamtstatistik
        total_issues = len(issue_attachments)
        total_attachments = sum(issue_attachments.values())
        print("\nZusammenfassung:")
        print(f"Anzahl Issues mit Attachments: {total_issues}")
        print(f"Gesamtzahl Attachments: {total_attachments}")
        if total_issues > 0:
            print(f"Durchschnittliche Anzahl Attachments pro Issue: {total_attachments/total_issues:.2f}")
        
        return issue_attachments
        
    except ET.ParseError as e:
        print(f"Fehler beim Parsen der XML-Datei: {e}")
    except FileNotFoundError:
        print(f"Die Datei wurde nicht gefunden.")
    except Exception as e:
        print(f"Ein unerwarteter Fehler ist aufgetreten: {e}")

# Pfade definieren
base_dir = os.path.dirname(__file__)
xml_path = 'D:/ULTRASAT.xml'
csv_path = os.path.join(base_dir, "output", "issue_mapping.csv")

# Funktion aufrufen
analyze_issue_attachments(xml_path, csv_path)