import pandas as pd

def extract_priorities_from_text(xml_file_path):
    with open(xml_file_path, 'r', encoding='utf-8') as file:
        lines = file.readlines()

    priorities = []
    for line in lines:
        if line.strip().startswith('<Priority') and 'id="' in line:
            attributes = {}
            for part in line.split():
                if '=' in part:
                    key, value = part.split('=', 1)
                    attributes[key.strip()] = value.strip('"')
            
            if 'id' in attributes:
                priorities.append(attributes)
    return priorities

def main(issues_csv_path, priorities_text_path, output_csv_path):
    # Lese issues.csv
    issues_df = pd.read_csv(issues_csv_path, delimiter=';')

    # Extrahiere Priorities aus dem Text
    priorities = extract_priorities_from_text(priorities_text_path)
    
    # Konvertiere die Liste von Dictionaries zu einem DataFrame
    priorities_df = pd.DataFrame(priorities)

    # Filtere Priorities basierend auf deren Präsenz in issues.csv
    matched_priorities_df = priorities_df[priorities_df['id'].isin(issues_df['priority'].astype(str))]
    
    # Speichere die gefilterten Priorities in eine neue CSV-Datei
    matched_priorities_df.to_csv(output_csv_path, index=False, sep=';')

if __name__ == '__main__':
    issues_csv_path = '../issues.csv'
    priorities_text_path = '../Diverses/entities.xml'
    output_csv_path = '../matched_priorities.csv'
    
    main(issues_csv_path, priorities_text_path, output_csv_path)
