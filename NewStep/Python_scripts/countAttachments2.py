import xml.etree.ElementTree as ET
from collections import defaultdict

def count_duplicate_attachments(xml_path):
    try:
        # XML-Datei einlesen und parsen
        tree = ET.parse(xml_path)
        root = tree.getroot()
        
        # Dictionary für Dateinamen und deren Häufigkeit
        file_count = defaultdict(int)
        
        # Alle attachment/item-Tags finden
        for item in root.findall(".//attachment/item/filename"):
            # Dateiname aus dem item-Tag extrahieren
            filename = item.text
            if filename:
                file_count[filename] += 1
        
        # Nur Einträge mit count > 1 sind Doubletten
        duplicates = {filename: count for filename, count in file_count.items() if count > 1}
        
        print("Gefundene Doubletten:")
        for filename, count in duplicates.items():
            print(f"Datei '{filename}' kommt {count} mal vor")
        
        print(f"\nGesamtanzahl unterschiedlicher Doubletten: {len(duplicates)}")
        
        # Gesamtanzahl der duplizierten Dateien (ohne Originale)
        total_duplicates = sum(count - 1 for count in duplicates.values())
        print(f"Gesamtanzahl duplizierter Dateien: {total_duplicates}")
        
        return duplicates
        
    except ET.ParseError as e:
        print(f"Fehler beim Parsen der XML-Datei: {e}")
    except FileNotFoundError:
        print(f"Die Datei {xml_path} wurde nicht gefunden.")
    except Exception as e:
        print(f"Ein unerwarteter Fehler ist aufgetreten: {e}")

# Pfad zur XML-Datei
xml_path = 'D:/ULTRASAT.xml'
count_duplicate_attachments(xml_path)