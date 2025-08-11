import xml.etree.ElementTree as ET
from xml.etree.ElementTree import ParseError
import os

def filter_issues_by_user_role(xml_file_path, display_name):
    """
    Filtert Issues, bei denen eine Person mit dem angegebenen Namen als 
    assignee oder creator eingetragen ist.
    
    Args:
        xml_file_path: Pfad zur XML-Datei
        display_name: Der zu suchende Anzeigename (z.B. "Nirmal Kaipachery")
    
    Returns:
        Eine Liste von Issue-Keys, bei denen der Benutzer gefunden wurde
    """
    try:
        # XML-Datei parsen
        tree = ET.parse(xml_file_path)
        root = tree.getroot()
        
        # Liste für gefundene Issues vorbereiten
        matching_issues = []
        roles_found = {}  # Um zu speichern, in welcher Rolle die Person gefunden wurde
        
        # Alle Issues durchsuchen
        for issue in root.findall(".//issue"):
            issue_key = issue.get("key")
            if not issue_key:
                # Versuchen, den Key aus einem eigenen Element zu lesen
                key_elem = issue.find("./key")
                if key_elem is not None and key_elem.text:
                    issue_key = key_elem.text
                    
            if not issue_key:
                continue  # Ohne Key kann das Issue nicht identifiziert werden
                
            found_in_issue = False
            
            # Prüfen, ob die Person als Assignee eingetragen ist
            assignee = issue.find(".//assignee")
            if assignee is not None:
                display_name_elem = assignee.find("displayName")
                if display_name_elem is not None and display_name_elem.text == display_name:
                    matching_issues.append(issue_key)
                    roles_found[issue_key] = roles_found.get(issue_key, []) + ["assignee"]
                    found_in_issue = True
            
            # Prüfen, ob die Person als Creator eingetragen ist
            if not found_in_issue:  # Nur prüfen, wenn nicht bereits gefunden
                creator = issue.find(".//creator")
                if creator is not None:
                    display_name_elem = creator.find("displayName")
                    if display_name_elem is not None and display_name_elem.text == display_name:
                        matching_issues.append(issue_key)
                        roles_found[issue_key] = roles_found.get(issue_key, []) + ["creator"]
            else:
                # Wenn bereits als Assignee gefunden, trotzdem Creator prüfen, um alle Rollen zu erfassen
                creator = issue.find(".//creator")
                if creator is not None:
                    display_name_elem = creator.find("displayName")
                    if display_name_elem is not None and display_name_elem.text == display_name:
                        # Rolle "creator" hinzufügen, falls noch nicht vorhanden
                        if "creator" not in roles_found.get(issue_key, []):
                            roles_found[issue_key] = roles_found.get(issue_key, []) + ["creator"]
        
        return matching_issues, roles_found
    
    except ParseError as e:
        print(f"Fehler beim Parsen der XML-Datei: {e}")
        return [], {}
    except Exception as e:
        print(f"Ein Fehler ist aufgetreten: {e}")
        return [], {}

def main():
    # Dateipfad und Namen konfigurieren
    xml_file_path = "D:\\ULTRASAT.xml"  # Pfad zur XML-Datei
    target_display_name = "Nirmal Kaipachery [X]"
    output_file = "..\\output\\kaipachery_role_issues_nextTry.txt"  # Ausgabedatei im Ordner output ein Level höher
    
    print(f"Suche nach Issues mit '{target_display_name}' als Assignee oder Creator...")
    
    # Issues filtern
    matching_issues, roles_found = filter_issues_by_user_role(xml_file_path, target_display_name)
    
    # Ergebnisse in Datei schreiben
    output_dir = os.path.dirname(output_file)
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
        
    with open(output_file, "w") as file:
        if matching_issues:
            # file.write(f"Issues mit '{target_display_name}' als Assignee oder Creator:\n")
            for issue_key in matching_issues:
                roles = ", ".join(roles_found.get(issue_key, []))
                file.write(f"{issue_key} ({roles})\n")
        else:
            file.write(f"Keine Issues mit '{target_display_name}' als Assignee oder Creator gefunden.\n")
    
    print(f"Ergebnisse wurden in die Datei '{output_file}' geschrieben.")
    print(f"Insgesamt {len(matching_issues)} Issues gefunden.")

if __name__ == "__main__":
    main()