import xml.etree.ElementTree as ET
from xml.etree.ElementTree import ParseError

def filter_issues_by_watcher(xml_file_path, lastname):
    """
    Filtert Issues, bei denen eine Person mit dem angegebenen Nachnamen als Watcher eingetragen ist.
    
    Args:
        xml_file_path: Pfad zur XML-Datei
        lastname: Der zu suchende Nachname des Watchers
    
    Returns:
        Eine Liste von Issue-Keys, bei denen der Watcher gefunden wurde
    """
    try:
        # XML-Datei parsen
        tree = ET.parse(xml_file_path)
        root = tree.getroot()
        
        # Liste für gefundene Issues vorbereiten
        matching_issues = []
        
        # Alle Issues durchsuchen
        for issue in root.findall(".//issue"):
            issue_key = issue.get("key")
            
            # Alle Watcher des Issues durchsuchen
            for watcher in issue.findall(".//watcher"):
                # Nachname des Watchers überprüfen
                watcher_lastname = watcher.find("lastName").text
                
                # Wenn der Nachname übereinstimmt, Issue-Key zur Liste hinzufügen
                if lastname in watcher_lastname:
                    matching_issues.append(issue_key)
                    break  # Zum nächsten Issue springen, da wir bereits eine Übereinstimmung gefunden haben
        
        return matching_issues
    
    except ParseError as e:
        print(f"Fehler beim Parsen der XML-Datei: {e}")
        return []
    except Exception as e:
        print(f"Ein Fehler ist aufgetreten: {e}")
        return []

def main():
    # Dateipfad und Nachname konfigurieren
    xml_file_path = "D:\\project_watchers.xml"  # Pfad zur XML-Datei
    target_lastname = "Ramarao Kulkarni [X]"
    output_file = "..\\output\\kulkarni_issues.txt"  # Ausgabedatei im Ordner output ein Level höher
    
    # Issues filtern
    matching_issues = filter_issues_by_watcher(xml_file_path, target_lastname)
    
    # Ergebnisse in Datei schreiben
    import os
    
    # Sicherstellen, dass der Zielordner existiert
    output_dir = os.path.dirname(output_file)
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
        
    with open(output_file, "w") as file:
        if matching_issues:
            # file.write(f"Gefundene Issues mit Watcher '{target_lastname}':\n")
            for issue_key in matching_issues:
                file.write(f"{issue_key}\n")
        else:
            file.write(f"Keine Issues mit Watcher '{target_lastname}' gefunden.\n")
    
    print(f"Ergebnisse wurden in die Datei '{output_file}' geschrieben.")

if __name__ == "__main__":
    main()