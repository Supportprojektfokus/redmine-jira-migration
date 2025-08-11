import re

def extract_components(entities_xml_path, output_csv_path):
    with open(entities_xml_path, 'r', encoding='utf-8') as file:
        lines = file.readlines()

    components = []
    for line in lines:
        if line.strip().startswith('<Component') and 'project="13504"' in line:
            attributes = re.findall(r'(\w+)="([^"]*)"', line)
            component_dict = {attr[0]: attr[1] for attr in attributes if attr[0] in ['id', 'project', 'name', 'description', 'lead']}
            if 'id' in component_dict and 'name' in component_dict:  # Sicherstellen, dass id und name vorhanden sind
                components.append(component_dict)
    
    # Speichern der Daten in eine CSV-Datei mit Semikolons als Trennzeichen
    with open(output_csv_path, 'w', newline='', encoding='utf-8-sig') as output_file:
        output_file.write('id;project;name;description;lead\n')
        for component in components:
            output_file.write('"{id}";"{project}";"{name}";"{description}";"{lead}"\n'.format(
                id=component.get('id', ''),
                project=component.get('project', ''),
                name=component.get('name', ''),
                description=component.get('description', ''),
                lead=component.get('lead', '')
            ))

# Anpassen Sie diese Pfade entsprechend Ihrem System
entities_xml_path = '../Diverses/entities.xml'
output_csv_path = '../matched_components.csv'

extract_components(entities_xml_path, output_csv_path)

print("Daten wurden erfolgreich extrahiert und in die CSV-Datei gespeichert.")
