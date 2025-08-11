import pandas as pd
import re

def main(issues_csv_path, entities_xml_path, output_csv_path):
    # Einlesen der issues.csv
    issues_df = pd.read_csv(issues_csv_path, delimiter=';')
    
    # Einlesen der XML-Datei und Extrahieren der relevanten <FileAttachment>-Zeilen
    with open(entities_xml_path, 'r', encoding='utf-8') as file:
        lines = file.readlines()
    
    attachments = []
    for line in lines:
        if line.strip().startswith('<FileAttachment') and 'issue="' in line:
            attributes = re.findall(r'(\w+)="([^"]*)"', line)
            attachment_dict = {attr[0]: attr[1] for attr in attributes if attr[0] in ['id', 'issue', 'mimetype', 'filename', 'created', 'author', 'filesize']}
            if 'issue' in attachment_dict and attachment_dict['issue'] in issues_df['id'].astype(str).values:
                attachments.append(attachment_dict)
    
    # Erstellen eines DataFrame aus den extrahierten Daten
    attachments_df = pd.DataFrame(attachments)
    
    # Speichern der Ergebnisse in eine CSV-Datei
    attachments_df.to_csv(output_csv_path, index=False, sep=';')

if __name__ == "__main__":
    issues_csv_path = '../issues.csv'
    entities_xml_path = '../Diverses/entities.xml'
    output_csv_path = '../matched_attachments.csv'
    
    main(issues_csv_path, entities_xml_path, output_csv_path)
