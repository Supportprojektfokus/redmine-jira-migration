import csv
import os

def convert_keys_to_ids():
    """
    Liest JIRA-Keys aus buehler_issues.txt, konvertiert sie mithilfe der
    issue_mapping.csv in Issue-IDs und speichert das Ergebnis in einer neuen Datei.
    """
    # Pfade definieren
    input_file = "..\\output\\kaipachery_issues.txt"
    mapping_file = "..\\output\\issue_mapping.csv"  # Versuche im übergeordneten Verzeichnis/output
    result_file = "..\\output\\kaipachery_issue_ids.txt"  # Ausgabe im selben Verzeichnis wie das Mapping
    
    print(f"Verwende Eingabedatei: {input_file}")
    print(f"Verwende Mapping-Datei: {mapping_file}")
    print(f"Ausgabedatei: {result_file}")
    
    # Falls die Mapping-Datei nicht gefunden wird, frage nach dem richtigen Pfad
    if not os.path.exists(mapping_file):
        print(f"Mapping-Datei nicht gefunden: {mapping_file}")
        mapping_file = input("Bitte geben Sie den vollständigen Pfad zur issue_mapping.csv ein: ")
    
    # Dictionary für das Mapping erstellen
    key_to_id_map = {}
    try:
        with open(mapping_file, 'r', encoding='utf-8') as csvfile:
            # Erste Zeile einlesen, um das Format zu bestimmen
            first_line = csvfile.readline().strip()
            csvfile.seek(0)  # Zurück zum Anfang der Datei
            
            print(f"Erste Zeile der Mapping-Datei: {first_line}")
            
            # Bestimme den Delimiter
            delimiter = ';' if ';' in first_line else ','
            
            # Versuche, die CSV-Datei mit dem erkannten Trennzeichen zu lesen
            try:
                reader = csv.reader(csvfile, delimiter=delimiter)
                header = next(reader)  # Überspringen der Kopfzeile
                
                for row in reader:
                    if len(row) >= 2:
                        key_to_id_map[row[0]] = row[1]
                    elif len(row) == 1 and delimiter in row[0]:
                        # Falls das CSV-Format nicht richtig erkannt wurde
                        parts = row[0].split(delimiter)
                        if len(parts) >= 2:
                            key_to_id_map[parts[0]] = parts[1]
            except Exception as csv_error:
                print(f"Einfaches CSV-Parsing fehlgeschlagen: {csv_error}")
                
                # Alternative Methode: Manuelles Parsing
                csvfile.seek(0)
                next(csvfile)  # Überspringen der Kopfzeile
                for line in csvfile:
                    if delimiter in line:
                        parts = line.strip().split(delimiter)
                        if len(parts) >= 2:
                            key_to_id_map[parts[0]] = parts[1]
        
        print(f"Anzahl geladener Mappings: {len(key_to_id_map)}")
        if len(key_to_id_map) > 0:
            print(f"Beispiel-Mapping: {list(key_to_id_map.items())[0]}")
    
    except Exception as e:
        print(f"Fehler beim Lesen der Mapping-Datei: {e}")
        return
    
    # JIRA-Keys aus der Eingabedatei lesen
    jira_keys = []
    try:
        with open(input_file, 'r', encoding='utf-8') as file:
            for line in file:
                # Jede Zeile als Issue-Key behandeln (nach Entfernung von Leerzeichen)
                key = line.strip()
                if key:  # Überspringe leere Zeilen
                    jira_keys.append(key)
        
        print(f"Anzahl der gelesenen Issue-Keys: {len(jira_keys)}")
        if len(jira_keys) > 0:
            print(f"Erste 5 Issue-Keys: {jira_keys[:5]}")
    
    except Exception as e:
        print(f"Fehler beim Lesen der Eingabedatei: {e}")
        return
    
    # Konvertierte Issue-IDs in neue Datei schreiben
    try:
        with open(result_file, 'w', encoding='utf-8') as file:
            # Schreibe einen klaren Header
            # file.write("# Issues mit Watcher 'Buehler [X]'\n")
            # file.write("# Format: JIRA-Key,Issue-ID\n")
            # file.write("#\n")
            
            matched_count = 0
            not_found_count = 0
            
            for key in jira_keys:
                if key in key_to_id_map:
                    file.write(f"{key_to_id_map[key]}\n")
                    matched_count += 1
                else:
                    file.write(f"{key},nicht_gefunden\n")
                    not_found_count += 1
            
            # Füge eine Zusammenfassung am Ende hinzu
            # file.write("#\n")
            # file.write(f"# Zusammenfassung: {matched_count} von {len(jira_keys)} Issues zugeordnet\n")
            
            print(f"Ergebnisse in {result_file} gespeichert.")
            print(f"Übereinstimmungen gefunden: {matched_count}")
            print(f"Keine Übereinstimmung gefunden: {not_found_count}")
            
            # Zeige die ersten paar Einträge an
            print("\nDie ersten 5 Zeilen der Ausgabedatei:")
            with open(result_file, 'r', encoding='utf-8') as read_file:
                for i, line in enumerate(read_file):
                    if i < 8:  # Header + erste 5 Datensätze
                        print(line.strip())
    
    except Exception as e:
        print(f"Fehler beim Schreiben der Ergebnisdatei: {e}")

if __name__ == "__main__":
    convert_keys_to_ids()