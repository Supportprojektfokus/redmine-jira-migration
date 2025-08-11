import pandas as pd
from tqdm import tqdm
import re  # Importiere die Regular Expressions Bibliothek

def extract_actions_from_text(xml_file_path):
    with open(xml_file_path, 'r', encoding='utf-8') as file:
        lines = file.readlines()

    actions = []
    current_action = {}
    capture_body = False
    body_content = ""
    for line in tqdm(lines, desc="Verarbeite XML"):
        if '<Action' in line and 'type="comment"' in line:
            # Verwende re.findall, um alle Attribute zu extrahieren
            attributes = re.findall(r'(\w+)="([^"]*)"', line)
            current_action = {attr[0]: attr[1] for attr in attributes}
            
            if '/>' not in line:  # Start capturing body if not a self-closing tag
                capture_body = True
                body_content = ""
            else:
                actions.append(current_action)
        elif capture_body:
            if '</Action>' in line:  # End capturing body
                capture_body = False
                current_action['body'] = body_content + line.split('</Action>')[0]
                actions.append(current_action)
                current_action = {}
            else:
                body_content += line
    return actions

# Der Rest des Scripts bleibt unverändert
def main(issues_csv_path, actions_text_path, output_csv_path):
    issues_df = pd.read_csv(issues_csv_path, delimiter=';')
    actions = extract_actions_from_text(actions_text_path)
    actions_df = pd.DataFrame(actions)
    matched_actions_df = actions_df[actions_df['issue'].isin(issues_df['id'].astype(str))]
    matched_actions_df.to_csv(output_csv_path, index=False, sep=';')

if __name__ == '__main__':
    issues_csv_path = '../issues.csv'
    actions_text_path = '../Diverses/entities.xml'
    output_csv_path = '../matched_actions.csv'
    
    main(issues_csv_path, actions_text_path, output_csv_path)
