import os
import csv
import xml.etree.ElementTree as ET

def convert_xml_to_csv(xml_path, output_folder):
    if not os.path.exists(xml_path):
        print(f"Die XML-Datei '{xml_path}' wurde nicht gefunden.")
        return
    
    try:
        tree = ET.parse(xml_path)
        root = tree.getroot()
    except Exception as e:
        print(f"Fehler beim Lesen der XML-Datei: {e}")
        return

    if not os.path.exists(output_folder):
        os.makedirs(output_folder)

    csv_path = os.path.join(output_folder, 'project_users.csv')
    
    with open(csv_path, mode='w', newline='', encoding='utf-8') as csv_file:
        writer = csv.writer(csv_file, delimiter=';')
        writer.writerow(['username', 'firstName', 'lastName', 'emailAddress'])
        
        for user in root.findall('user'):
            try:
                username = user.find('username').text if user.find('username') is not None else ''
                first_name = user.find('firstName').text if user.find('firstName') is not None else ''
                last_name = user.find('lastName').text if user.find('lastName') is not None else ''
                email = user.find('emailAddress').text if user.find('emailAddress') is not None else ''
                writer.writerow([username, first_name, last_name, email])
                print(f"Verarbeite User: {username}")
            except Exception as e:
                print(f"Fehler bei User {username}: {e}")
    
    print(f"Die Daten wurden erfolgreich in '{csv_path}' gespeichert.")

if __name__ == "__main__":
    xml_file_path = r"D:\\project_users.xml"
    base_dir = os.path.dirname(__file__)  # Aktuelles Verzeichnis des Scripts
    output_dir = os.path.join(base_dir, "output")
    convert_xml_to_csv(xml_file_path, output_dir)