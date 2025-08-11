import os
import csv
import xml.etree.ElementTree as ET

def read_existing_users(xml_path):
    """
    Liest die bestehenden Usernames aus der project_users.xml
    """
    existing_users = set()
    if os.path.exists(xml_path):
        try:
            tree = ET.parse(xml_path)
            root = tree.getroot()
            for user in root.findall('.//user'):
                username = user.findtext('username')
                if username:
                    existing_users.add(username)
            print(f"Gefundene existierende User: {len(existing_users)}")
        except Exception as e:
            print(f"Fehler beim Lesen der existierenden User: {e}")
    return existing_users

def merge_watchers_to_xml(watchers_xml_path, users_xml_path):
    """
    Fügt neue Watcher zur project_users.xml hinzu, wenn sie noch nicht existieren
    """
    if not os.path.exists(watchers_xml_path):
        print(f"Die Watcher-XML-Datei '{watchers_xml_path}' wurde nicht gefunden.")
        return

    try:
        # Lade existierende User
        existing_users = read_existing_users(users_xml_path)
        
        # Parse oder erstelle users XML
        if os.path.exists(users_xml_path):
            tree = ET.parse(users_xml_path)
            root = tree.getroot()
        else:
            root = ET.Element('users')
            tree = ET.ElementTree(root)
        
        # Parse watchers XML
        watchers_tree = ET.parse(watchers_xml_path)
        watchers_root = watchers_tree.getroot()
        
        # Zähler für neue User
        new_users_count = 0
        
        # Verarbeite alle Watcher
        for watcher in watchers_root.findall('.//watcher'):
            username = watcher.findtext('username')
            if username and username not in existing_users:
                # Erstelle neuen User-Eintrag
                user_elem = ET.SubElement(root, 'user')
                
                # Füge die Felder hinzu
                username_elem = ET.SubElement(user_elem, 'username')
                username_elem.text = username
                
                first_name_elem = ET.SubElement(user_elem, 'firstName')
                first_name_elem.text = watcher.findtext('firstName', '')
                
                last_name_elem = ET.SubElement(user_elem, 'lastName')
                last_name_elem.text = watcher.findtext('lastName', '')
                
                email_elem = ET.SubElement(user_elem, 'emailAddress')
                email_elem.text = watcher.findtext('emailAddress', '')
                
                existing_users.add(username)
                new_users_count += 1
                print(f"Neuer User hinzugefügt: {username}")
        
        # Speichere die aktualisierte XML
        tree.write(users_xml_path, encoding='utf-8', xml_declaration=True)
        print(f"\nVerarbeitung abgeschlossen:")
        print(f"- {new_users_count} neue User hinzugefügt")
        print(f"- {len(existing_users)} User insgesamt")
        
    except Exception as e:
        print(f"Fehler beim Verarbeiten der XML: {e}")
        return

if __name__ == "__main__":
    watchers_xml_path = 'D:/project_watchers.xml'
    users_xml_path = 'D:/project_users.xml'
    merge_watchers_to_xml(watchers_xml_path, users_xml_path)