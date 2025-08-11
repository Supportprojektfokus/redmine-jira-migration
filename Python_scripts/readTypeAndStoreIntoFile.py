import pandas as pd
import re

def extract_issue_types_from_text(xml_file_path):
    with open(xml_file_path, 'r', encoding='utf-8') as file:
        lines = file.readlines()

    # Kompilieren des regulären Ausdrucks für die Extraktion von Attributen
    attribute_pattern = re.compile(r'(\w+)="([^"]*)"')

    issue_types = []
    for line in lines:
        if line.strip().startswith('<IssueType') and 'id="' in line:
            attributes = {}
            # Verwenden des regulären Ausdrucks, um alle Attribute zu extrahieren
            for match in attribute_pattern.finditer(line):
                key, value = match.groups()
                attributes[key] = value

            if 'id' in attributes:
                issue_types.append(attributes)
    return issue_types

def main(issues_csv_path, issue_types_text_path, output_csv_path):
    # Lese issues.csv
    issues_df = pd.read_csv(issues_csv_path, delimiter=';')

    # Extrahiere IssueTypes aus dem Text
    issue_types = extract_issue_types_from_text(issue_types_text_path)
    
    # Konvertiere die Liste von Dictionaries zu einem DataFrame
    issue_types_df = pd.DataFrame(issue_types)

    # Filtere IssueTypes basierend auf deren Präsenz in issues.csv
    matched_issue_types_df = issue_types_df[issue_types_df['id'].isin(issues_df['type'].astype(str))]
    
    # Speichere die gefilterten IssueTypes in eine neue CSV-Datei
    matched_issue_types_df.to_csv(output_csv_path, index=False, sep=';')

if __name__ == '__main__':
    issues_csv_path = '../issues.csv'
    issue_types_text_path = '../Diverses/entities.xml'
    output_csv_path = '../matched_type.csv'
    
    main(issues_csv_path, issue_types_text_path, output_csv_path)
