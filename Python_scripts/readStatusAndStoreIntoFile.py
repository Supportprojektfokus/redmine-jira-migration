import re
import pandas as pd

def extract_attributes_from_line(line):
    # Regulärer Ausdruck, um key="value"-Paare zu finden, wobei value Leerzeichen enthalten kann
    attribute_pattern = re.compile(r'(\w+)="([^"]*)"')
    attributes = dict(attribute_pattern.findall(line))
    return attributes

def main(issues_csv_path, statuses_xml_path, output_csv_path):
    issues_df = pd.read_csv(issues_csv_path, delimiter=';')
    
    with open(statuses_xml_path, 'r', encoding='utf-8') as file:
        lines = file.readlines()
    
    statuses = []
    for line in lines:
        if line.strip().startswith('<Status') and 'id="' in line:
            attributes = extract_attributes_from_line(line)
            if 'id' in attributes:
                statuses.append(attributes)
    
    statuses_df = pd.DataFrame(statuses)
    matched_statuses_df = statuses_df[statuses_df['id'].isin(issues_df['status'].astype(str))]
    matched_statuses_df.to_csv(output_csv_path, index=False, sep=';')

if __name__ == "__main__":
    issues_csv_path = '../issues.csv'
    statuses_xml_path = '../Diverses/entities.xml'
    output_csv_path = '../matched_status.csv'
    
    main(issues_csv_path, statuses_xml_path, output_csv_path)
