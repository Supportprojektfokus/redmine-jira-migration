import xml.etree.ElementTree as ET
import os

def extract_distinct_creators_assignees(xml_file_path):
    """
    Extrahiert alle eindeutigen Creator und Assignee aus der XML-Datei.
    
    Args:
        xml_file_path: Pfad zur XML-Datei
    
    Returns:
        Zwei Listen mit eindeutigen Creator- und Assignee-Namen
    """
    try:
        # XML-Datei parsen
        print(f"Lade XML-Datei: {xml_file_path}...")
        tree = ET.parse(xml_file_path)
        root = tree.getroot()
        
        # Sets für eindeutige Namen (verhindert Duplikate)
        creators = set()
        assignees = set()
        
        # Alle Issues durchsuchen
        print("Extrahiere eindeutige Creator und Assignee...")
        issues = root.findall(".//issue")
        total_issues = len(issues)
        print(f"Insgesamt {total_issues} Issues gefunden in der XML-Datei.")
        
        for i, issue in enumerate(issues):
            # Statusanzeige für große XML-Dateien
            if i % 100 == 0 and i > 0:
                print(f"Fortschritt: {i}/{total_issues} Issues überprüft...")
            
            # Creator finden und hinzufügen
            creator = issue.find(".//creator")
            if creator is not None:
                display_name = creator.find("displayName")
                if display_name is not None and display_name.text:
                    creators.add(display_name.text)
            
            # Assignee finden und hinzufügen
            assignee = issue.find(".//assignee")
            if assignee is not None:
                display_name = assignee.find("displayName")
                if display_name is not None and display_name.text:
                    assignees.add(display_name.text)
        
        # In Listen umwandeln und sortieren
        creator_list = sorted(list(creators))
        assignee_list = sorted(list(assignees))
        
        print(f"\nAbgeschlossen. {len(creator_list)} eindeutige Creator und {len(assignee_list)} eindeutige Assignees gefunden.")
        return creator_list, assignee_list
    
    except Exception as e:
        print(f"Fehler: {e}")
        return [], []

def main():
    xml_file_path = "D:\\ULTRASAT.xml"
    
    # Ausgabedateien definieren
    output_folder = "..\\output"
    if not os.path.exists(output_folder):
        os.makedirs(output_folder)
    
    creator_output_file = os.path.join(output_folder, "distinct_creators.txt")
    assignee_output_file = os.path.join(output_folder, "distinct_assignees.txt")
    combined_output_file = os.path.join(output_folder, "distinct_users.txt")
    
    # Suche durchführen
    creators, assignees = extract_distinct_creators_assignees(xml_file_path)
    
    # Liste der eindeutigen Creator in Datei schreiben
    with open(creator_output_file, "w", encoding="utf-8") as f:
        for creator in creators:
            f.write(f"{creator}\n")
    
    print(f"Eindeutige Creator wurden in die Datei {creator_output_file} geschrieben.")
    
    # Liste der eindeutigen Assignees in Datei schreiben
    with open(assignee_output_file, "w", encoding="utf-8") as f:
        for assignee in assignees:
            f.write(f"{assignee}\n")
    
    print(f"Eindeutige Assignees wurden in die Datei {assignee_output_file} geschrieben.")
    
    # Kombinierte Liste aller eindeutigen Benutzer in Datei schreiben
    all_users = sorted(list(set(creators).union(set(assignees))))
    
    with open(combined_output_file, "w", encoding="utf-8") as f:
        for user in all_users:
            is_creator = "Creator" if user in creators else ""
            is_assignee = "Assignee" if user in assignees else ""
            roles = ", ".join(filter(None, [is_creator, is_assignee]))
            f.write(f"{user} ({roles})\n")
    
    print(f"Kombinierte Liste aller eindeutigen Benutzer wurde in die Datei {combined_output_file} geschrieben.")

if __name__ == "__main__":
    main()