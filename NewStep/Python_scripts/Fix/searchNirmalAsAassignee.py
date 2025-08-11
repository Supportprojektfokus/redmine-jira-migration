import xml.etree.ElementTree as ET
import os

def find_issues_by_creator(xml_file_path, creator_display_name):
    """
    Sucht in der XML-Datei nach Issues, bei denen ein bestimmter Benutzer als Creator eingetragen ist.
    
    Args:
        xml_file_path: Pfad zur XML-Datei
        creator_display_name: Der zu suchende Anzeigename des Creators
    
    Returns:
        Eine Liste von Issue-Keys, bei denen der Creator gefunden wurde
    """
    try:
        # XML-Datei parsen
        print(f"Lade XML-Datei: {xml_file_path}...")
        tree = ET.parse(xml_file_path)
        root = tree.getroot()
        
        # Liste für gefundene Issues vorbereiten
        matching_issues = []
        
        # Alle Issues durchsuchen
        print("Suche nach Issues mit dem angegebenen Creator...")
        issues = root.findall(".//issue")
        total_issues = len(issues)
        print(f"Insgesamt {total_issues} Issues gefunden in der XML-Datei.")
        
        for i, issue in enumerate(issues):
            # Statusanzeige für große XML-Dateien
            if i % 100 == 0 and i > 0:
                print(f"Fortschritt: {i}/{total_issues} Issues überprüft...")
            
            # Issue-Key finden
            key_elem = issue.find(".//key")
            if key_elem is None or not key_elem.text:
                continue
            
            issue_key = key_elem.text
            
            # Creator-Element finden
            creator = issue.find(".//assignee")
            if creator is None:
                continue
            
            # displayName des Creators überprüfen
            display_name = creator.find("displayName")
            if display_name is not None and display_name.text == creator_display_name:
                matching_issues.append(issue_key)
                print(f"Gefunden: {issue_key} hat {creator_display_name} als Creator")
        
        print(f"\nAbgeschlossen. Insgesamt {len(matching_issues)} Issues mit {creator_display_name} als Creator gefunden.")
        return matching_issues
    
    except Exception as e:
        print(f"Fehler: {e}")
        return []

def main():
    xml_file_path = "D:\\ULTRASAT.xml"
    creator_display_name = "Nirmal Kaipachery [X]"
    
    # Ausgabedatei definieren
    output_folder = "..\\output"
    if not os.path.exists(output_folder):
        os.makedirs(output_folder)
    
    output_file = os.path.join(output_folder, "kaipachery_creator_issues.txt")
    
    # Suche durchführen
    matching_issues = find_issues_by_creator(xml_file_path, creator_display_name)
    
    # Ergebnisse in Datei schreiben
    with open(output_file, "w", encoding="utf-8") as f:
        for issue_key in matching_issues:
            f.write(f"{issue_key}\n")
    
    print(f"Ergebnisse wurden in die Datei {output_file} geschrieben.")

if __name__ == "__main__":
    main()