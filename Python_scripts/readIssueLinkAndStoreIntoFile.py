import pandas as pd

def extract_issue_links_from_text(xml_file_path):
    with open(xml_file_path, 'r', encoding='utf-8') as file:
        lines = file.readlines()

    issue_links = []
    for line in lines:
        if line.strip().startswith('<IssueLink') and 'id="' in line:
            attributes = {}
            for part in line.split():
                if '=' in part:
                    key, value = part.split('=', 1)
                    attributes[key.strip()] = value.strip('"').rstrip('"/>')
            
            if 'id' in attributes and 'source' in attributes:
                issue_links.append(attributes)
    return issue_links

def main(issues_csv_path, issue_links_text_path, output_csv_path):
    # Lese issues.csv
    issues_df = pd.read_csv(issues_csv_path, delimiter=';')

    # Extrahiere IssueLinks aus dem Text
    issue_links = extract_issue_links_from_text(issue_links_text_path)
    
    # Konvertiere die Liste von Dictionaries zu einem DataFrame
    issue_links_df = pd.DataFrame(issue_links)

    # Filtere IssueLinks basierend auf deren Präsenz in issues.csv
    matched_issue_links_df = issue_links_df[issue_links_df['source'].isin(issues_df['id'].astype(str))]
    
    # Speichere die gefilterten IssueLinks in eine neue CSV-Datei
    matched_issue_links_df.to_csv(output_csv_path, index=False, sep=';')

if __name__ == '__main__':
    issues_csv_path = '../issues.csv'
    issue_links_text_path = '../Diverses/entities.xml'
    output_csv_path = '../matched_issue_links.csv'
    
    main(issues_csv_path, issue_links_text_path, output_csv_path)
