import csv
import os

def verify_keys_and_ids():
    """
    Überprüft, ob die JIRA-Keys in kaipachery_role_issues.txt korrekt
    zu den IDs in kaipachery_role_issue_ids.txt konvertiert wurden,
    basierend auf dem Mapping in issue_mapping.csv.
    """
    # Pfade definieren
    keys_file = "..\\output\\kaipachery_role_issues.txt"
    ids_file = "..\\output\\kaipachery_role_issue_ids.txt"
    mapping_file = "..\\output\\issue_mapping.csv"
    result_file = "..\\output\\kaipachery_verification_results.txt"
    
    print(f"Verwende Keys-Datei: {keys_file}")
    print(f"Verwende IDs-Datei: {ids_file}")
    print(f"Verwende Mapping-Datei: {mapping_file}")
    print(f"Ausgabedatei: {result_file}")
    
    # Dictionary für das Mapping erstellen (Key -> ID)
    key_to_id_map = {}
    # Dictionary für das reverse Mapping erstellen (ID -> Key)
    id_to_key_map = {}
    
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
                    id_to_key_map[row[1]] = row[0]
                elif len(row) == 1 and delimiter in row[0]:
                    parts = row[0].split(delimiter)
                    if len(parts) >= 2:
                        key_to_id_map[parts[0]] = parts[1]
                        id_to_key_map[parts[1]] = parts[0]
        
        print(f"Anzahl geladener Mappings: {len(key_to_id_map)}")
        if len(key_to_id_map) > 0:
            print(f"Beispiel-Mapping: {list(key_to_id_map.items())[0]}")
    
    except Exception as e:
        print(f"Fehler beim Lesen der Mapping-Datei: {e}")
        return
    
    # JIRA-Keys aus der Keys-Datei lesen
    jira_keys = []
    try:
        with open(keys_file, 'r', encoding='utf-8') as file:
            for line in file:
                key = line.strip()
                if key:  # Überspringe leere Zeilen
                    # Wenn der Key Klammern enthält (wegen der Rollendarstellung), entferne sie
                    if '(' in key:
                        key = key.split('(')[0].strip()
                    jira_keys.append(key)
        
        print(f"Anzahl der gelesenen JIRA-Keys: {len(jira_keys)}")
        if len(jira_keys) > 0:
            print(f"Erste 5 JIRA-Keys: {jira_keys[:5]}")
    
    except Exception as e:
        print(f"Fehler beim Lesen der Keys-Datei: {e}")
        return
    
    # Issue-IDs aus der IDs-Datei lesen
    issue_ids = []
    try:
        with open(ids_file, 'r', encoding='utf-8') as file:
            for line in file:
                id_value = line.strip()
                if id_value:  # Überspringe leere Zeilen
                    # Wenn die ID mit "nicht_gefunden_" beginnt, ignoriere sie für die Überprüfung
                    if not id_value.startswith("nicht_gefunden_"):
                        issue_ids.append(id_value)
        
        print(f"Anzahl der gelesenen Issue-IDs: {len(issue_ids)}")
        if len(issue_ids) > 0:
            print(f"Erste 5 Issue-IDs: {issue_ids[:5]}")
    
    except Exception as e:
        print(f"Fehler beim Lesen der IDs-Datei: {e}")
        return
    
    # Ergebnisse der Überprüfung in Datei schreiben
    try:
        with open(result_file, 'w', encoding='utf-8') as file:
            file.write("# Überprüfungsergebnisse für Kaipachery Issues\n")
            file.write("#\n")
            
            # 1. Prüfen, ob alle Keys korrekt zu IDs konvertiert wurden
            file.write("## 1. Überprüfung der JIRA-Keys -> IDs\n")
            
            correct_count = 0
            incorrect_count = 0
            missing_in_mapping_count = 0
            missing_in_ids_count = 0
            
            expected_ids = []
            
            for key in jira_keys:
                if key in key_to_id_map:
                    expected_id = key_to_id_map[key]
                    expected_ids.append(expected_id)
                    
                    if expected_id in issue_ids:
                        file.write(f"✓ {key} wurde korrekt zu {expected_id} konvertiert\n")
                        correct_count += 1
                    else:
                        file.write(f"✗ {key} sollte zu {expected_id} konvertiert werden, aber ID fehlt in der IDs-Datei\n")
                        missing_in_ids_count += 1
                else:
                    file.write(f"! {key} fehlt im Mapping\n")
                    missing_in_mapping_count += 1
            
            # 2. Prüfen, ob alle IDs zu einem erwarteten Key gehören
            file.write("\n## 2. Überprüfung der IDs -> JIRA-Keys\n")
            
            unexpected_ids_count = 0
            
            for id_value in issue_ids:
                if id_value not in expected_ids:
                    if id_value in id_to_key_map:
                        original_key = id_to_key_map[id_value]
                        file.write(f"? Unerwartete ID {id_value} (gehört zu {original_key}) in der IDs-Datei\n")
                    else:
                        file.write(f"? Unerwartete ID {id_value} (nicht im Mapping) in der IDs-Datei\n")
                    unexpected_ids_count += 1
            
            # Zusammenfassung schreiben
            file.write("\n## Zusammenfassung\n")
            file.write(f"- Korrekt konvertierte Keys: {correct_count}\n")
            file.write(f"- Fehlende Keys im Mapping: {missing_in_mapping_count}\n")
            file.write(f"- Keys mit fehlender ID in der IDs-Datei: {missing_in_ids_count}\n")
            file.write(f"- Unerwartete IDs in der IDs-Datei: {unexpected_ids_count}\n")
            
            # Vollständige Listen für Details
            if missing_in_mapping_count > 0:
                file.write("\n### Keys, die im Mapping fehlen:\n")
                for key in jira_keys:
                    if key not in key_to_id_map:
                        file.write(f"- {key}\n")
            
            if missing_in_ids_count > 0:
                file.write("\n### Keys, deren ID in der IDs-Datei fehlt:\n")
                for key in jira_keys:
                    if key in key_to_id_map and key_to_id_map[key] not in issue_ids:
                        file.write(f"- {key} (ID: {key_to_id_map[key]})\n")
            
            if unexpected_ids_count > 0:
                file.write("\n### Unerwartete IDs in der IDs-Datei:\n")
                for id_value in issue_ids:
                    if id_value not in expected_ids:
                        if id_value in id_to_key_map:
                            file.write(f"- {id_value} (Key: {id_to_key_map[id_value]})\n")
                        else:
                            file.write(f"- {id_value} (unbekannter Key)\n")
        
        print(f"Ergebnisse wurden in {result_file} gespeichert.")
        print(f"Korrekt konvertierte Keys: {correct_count}")
        print(f"Fehlende Keys im Mapping: {missing_in_mapping_count}")
        print(f"Keys mit fehlender ID in der IDs-Datei: {missing_in_ids_count}")
        print(f"Unerwartete IDs in der IDs-Datei: {unexpected_ids_count}")
    
    except Exception as e:
        print(f"Fehler beim Schreiben der Ergebnisdatei: {e}")

if __name__ == "__main__":
    verify_keys_and_ids()