import re

def extract_specific_project(entities_xml_path, output_csv_path, target_id):
    with open(entities_xml_path, 'r', encoding='utf-8') as file:
        lines = file.readlines()

    # Bereiten Sie ein leeres Dictionary für das gesuchte Projekt vor
    project = None
    for line in lines:
        # Überprüfen Sie, ob die Zeile die target_id enthält
        if '<Project' in line and f'id="{target_id}"' in line:
            # Extrahieren Sie alle Attribute aus der Zeile
            attributes = re.findall(r'(\w+)="([^"]*)"', line)
            project_dict = {attr[0]: attr[1] for attr in attributes}
            # Überprüfen, ob die ID des Projekts der target_id entspricht
            if project_dict.get('id') == target_id:
                project = project_dict
                break
    
    # Wenn ein Projekt gefunden wurde, schreiben Sie es in die CSV-Datei
    if project:
        with open(output_csv_path, 'w', newline='', encoding='utf-8-sig') as output_file:
            output_file.write('id;key;name;url;lead;description;projecttype\n')
            output_file.write('"{id}";"{key}";"{name}";"{url}";"{lead}";"{description}";"{projecttype}"\n'.format(
                id=project.get('id', ''),
                key=project.get('key', ''),
                name=project.get('name', ''),
                url=project.get('url', ''),
                lead=project.get('lead', ''),
                description=project.get('description', ''),
                projecttype=project.get('projecttype', '')
            ))

# Anpassen Sie diese Pfade entsprechend Ihrem System
entities_xml_path = '../Diverses/entities.xml'
output_csv_path = '../project_13504.csv'

# Ziel-ID für die Filterung
target_id = "13504"

extract_specific_project(entities_xml_path, output_csv_path, target_id)

print("Projektdaten für ID 13504 wurden erfolgreich extrahiert und in die CSV-Datei gespeichert.")
