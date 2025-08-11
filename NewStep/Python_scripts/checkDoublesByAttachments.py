import xml.etree.ElementTree as ET
from collections import defaultdict
import os
from datetime import datetime

def count_duplicate_attachments_per_ticket(xml_path, output_path):
    try:
        # Sicherstellen, dass der Output-Ordner existiert
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        
        # XML-Datei einlesen und parsen
        tree = ET.parse(xml_path)
        root = tree.getroot()
        
        # Dictionary für Tickets und ihre Anhänge
        ticket_files = defaultdict(lambda: defaultdict(list))
        
        # Ausgabestring vorbereiten
        output_lines = []
        output_lines.append("Analyse der Doubletten pro Ticket")
        output_lines.append("=" * 50)
        output_lines.append(f"Erstellt am: {datetime.now().strftime('%d.%m.%Y %H:%M:%S')}")
        output_lines.append("=" * 50 + "\n")
        
        # Alle Tickets durchsuchen
        for ticket in root.findall(".//issue"):
            ticket_id = ticket.find("key").text if ticket.find("key") is not None else "Unbekannt"
            
            # Alle Anhänge im Ticket finden
            for item in ticket.findall(".//attachment/item/filename"):
                filename = item.text
                if filename:
                    ticket_files[ticket_id][filename].append(item)
        
        # Analyse der Doubletten pro Ticket
        total_tickets_with_duplicates = 0
        total_duplicates = 0
        
        for ticket_id, files in ticket_files.items():
            # Finden der Doubletten im aktuellen Ticket
            duplicates = {filename: len(items) for filename, items in files.items() if len(items) > 1}
            
            if duplicates:
                total_tickets_with_duplicates += 1
                output_lines.append(f"\nTicket-Key: {ticket_id}")
                output_lines.append("Gefundene Doubletten:")
                for filename, count in duplicates.items():
                    output_lines.append(f"  - Datei '{filename}' kommt {count} mal vor")
                    total_duplicates += count - 1  # Anzahl der Duplikate (ohne Original)
        
        output_lines.append("\nZusammenfassung:")
        output_lines.append("-" * 20)
        output_lines.append(f"Anzahl Tickets mit Doubletten: {total_tickets_with_duplicates}")
        output_lines.append(f"Gesamtanzahl duplizierter Dateien: {total_duplicates}")
        
        # Ausgabe in Datei schreiben
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write('\n'.join(output_lines))
            
        print(f"Analyse wurde in die Datei {output_path} geschrieben.")
        
        return ticket_files
        
    except ET.ParseError as e:
        error_msg = f"Fehler beim Parsen der XML-Datei: {e}"
        print(error_msg)
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(error_msg)
    except FileNotFoundError:
        error_msg = f"Die Datei {xml_path} wurde nicht gefunden."
        print(error_msg)
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(error_msg)
    except Exception as e:
        error_msg = f"Ein unerwarteter Fehler ist aufgetreten: {e}"
        print(error_msg)
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(error_msg)

# Pfade definieren
base_dir = os.path.dirname(__file__)
xml_path = 'D:/ULTRASAT.xml'
output_path = os.path.join(base_dir, "output", "attachment_doubles.txt")

# Funktion aufrufen
count_duplicate_attachments_per_ticket(xml_path, output_path)