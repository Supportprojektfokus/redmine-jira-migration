import csv
import os

def convert_keys_to_ids():
    """
    Liest JIRA-Keys aus kulkarni_role_issues.txt, konvertiert sie mithilfe der
    issue_mapping.csv in Issue-IDs und speichert das Ergebnis in einer neuen Datei.
    """
    # Pfade definieren
    input_file = "..\\output\\kaipachery_role_issues.txt"
    mapping_file = "..\\output\\issue_mapping.csv"  # Versuche im übergeordneten Verzeichnis/output
    result_file = "..\\output\\kaipachery_role_issue_ids.txt"  # Ausgabe im selben Verzeichnis wie das Mapping
    
    print(f"Verwende Eingabedatei: {input_file}")
    print(f"Verwende Mapping-Datei: {mapping_file}")
    print(f"Ausgabedatei: {result_file}")
    
    # Falls die Mapping-Datei nicht gefunden wird, versuche eine alternative Quelle
    if not os.path.exists(mapping_file):
        print(f"Mapping-Datei nicht gefunden: {mapping_file}")
        
        # Versuche, aus der buehler_issue_ids.txt ein Mapping zu erstellen
        alt_mapping_file = "kaipachery_issue_ids.txt"
        if os.path.exists(alt_mapping_file):
            print(f"Verwende alternative Mapping-Quelle: {alt_mapping_file}")
            key_to_id_map = {}
            
            with open(alt_mapping_file, 'r', encoding='utf-8') as mapfile:
                for line in mapfile:
                    line = line.strip()
                    if ',' in line:
                        parts = line.split(',')
                        if len(parts) >= 2:
                            key_to_id_map[parts[0]] = parts[1]
            
            print(f"Aus {alt_mapping_file} wurden {len(key_to_id_map)} Mappings geladen.")
        else:
            # Wenn keine alternative Quelle gefunden wurde, nach Pfad fragen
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
                    
                    # CSV lesen
                    reader = csv.reader(csvfile, delimiter=delimiter)
                    header = next(reader)  # Überspringen der Kopfzeile
                    
                    for row in reader:
                        if len(row) >= 2:
                            key_to_id_map[row[0]] = row[1]
                        elif len(row) == 1 and delimiter in row[0]:
                            parts = row[0].split(delimiter)
                            if len(parts) >= 2:
                                key_to_id_map[parts[0]] = parts[1]
            except Exception as e:
                print(f"Fehler beim Lesen der Mapping-Datei: {e}")
                return
    else:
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
                
                # CSV lesen
                reader = csv.reader(csvfile, delimiter=delimiter)
                header = next(reader)  # Überspringen der Kopfzeile
                
                for row in reader:
                    if len(row) >= 2:
                        key_to_id_map[row[0]] = row[1]
                    elif len(row) == 1 and delimiter in row[0]:
                        parts = row[0].split(delimiter)
                        if len(parts) >= 2:
                            key_to_id_map[parts[0]] = parts[1]
        except Exception as e:
            print(f"Fehler beim Lesen der Mapping-Datei: {e}")
            return
    
    print(f"Anzahl geladener Mappings: {len(key_to_id_map)}")
    if len(key_to_id_map) > 0:
        print(f"Beispiel-Mapping: {list(key_to_id_map.items())[0]}")
    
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
            matched_count = 0
            not_found_count = 0
            
            for key in jira_keys:
                if key in key_to_id_map:
                    # Nur die ID ohne den Jira-Key schreiben
                    file.write(f"{key_to_id_map[key]}\n")
                    matched_count += 1
                else:
                    # Bei Nicht-Übereinstimmung ein Format wählen
                    file.write(f"nicht_gefunden_{key}\n")
                    not_found_count += 1
            
            print(f"Ergebnisse in {result_file} gespeichert.")
            print(f"Übereinstimmungen gefunden: {matched_count}")
            print(f"Keine Übereinstimmung gefunden: {not_found_count}")
            
            # Zeige die ersten paar Einträge an
            print("\nDie ersten 5 Zeilen der Ausgabedatei:")
            with open(result_file, 'r', encoding='utf-8') as read_file:
                for i, line in enumerate(read_file):
                    if i < 5:  # Ersten 5 Datensätze
                        print(line.strip())
    
    except Exception as e:
        print(f"Fehler beim Schreiben der Ergebnisdatei: {e}")

if __name__ == "__main__":
    convert_keys_to_ids()