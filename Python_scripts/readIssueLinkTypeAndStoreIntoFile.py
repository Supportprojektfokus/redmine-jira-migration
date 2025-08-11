import pandas as pd
import re

def extract_issue_link_types_from_text(xml_file_path):
    with open(xml_file_path, 'r', encoding='utf-8') as file:
        lines = file.readlines()

    # Kompilieren des regulären Ausdrucks für die Extraktion von Attributen
    attribute_pattern = re.compile(r'(\w+)="([^"]*)"')

    issue_link_types = []
    for line in lines:
        if line.strip().startswith('<IssueLinkType') and 'id="' in line:
            attributes = {}
            # Verwenden des regulären Ausdrucks, um alle Attribute zu extrahieren
            for match in attribute_pattern.finditer(line):
                key, value = match.groups()
                attributes[key] = value

            if 'id' in attributes and 'linkname' in attributes:
                issue_link_types.append(attributes)
    return issue_link_types

def main(issue_types_text_path, output_csv_path):
    # Extrahiere IssueLinkTypes aus dem Text
    issue_link_types = extract_issue_link_types_from_text(issue_types_text_path)
    
    # Konvertiere die Liste von Dictionaries zu einem DataFrame
    issue_link_types_df = pd.DataFrame(issue_link_types)

    # Speichere die gefilterten IssueLinkTypes in eine neue CSV-Datei
    issue_link_types_df.to_csv(output_csv_path, index=False, sep=';', columns=['id', 'linkname'])

if __name__ == '__main__':
    issue_types_text_path = '../Diverses/entities.xml'
    output_csv_path = '../mapped_IssueLinkType.csv'
    
    main(issue_types_text_path, output_csv_path)
