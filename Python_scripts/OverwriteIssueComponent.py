import pandas as pd
import re

def main():
    # Pfade zu den Dateien
    entities_xml_path = '../Diverses/entities.xml'
    issues_csv_path = '../issues.csv'
    matched_components_csv_path = '../matched_components.csv'

    # XML-Datei als Textdatei mit UTF-8 Codierung lesen
    with open(entities_xml_path, 'r', encoding='utf-8') as file:
        xml_content = file.readlines()

    # CSV-Dateien lesen
    issues_df = pd.read_csv(issues_csv_path, sep=';')
    matched_components_df = pd.read_csv(matched_components_csv_path, sep=';')

    # Regex, um die relevanten XML-Zeilen zu finden
    pattern = (r"<NodeAssociation .*?sourceNodeId=\"(\d+)\" .*?"
               r"sourceNodeEntity=\"Issue\" .*?sinkNodeId=\"(\d+)\" .*?"
               r"sinkNodeEntity=\"Component\"")

    # Durch die XML-Zeilen iterieren und nach passenden Zeilen suchen
    for line in xml_content:
        match = re.search(pattern, line)
        if match:
            source_node_id = match.group(1)
            sink_node_id = match.group(2)

            # Prüfen, ob source_node_id und sink_node_id in den CSV-Dateien vorhanden sind
            if (int(source_node_id) in issues_df['id'].values) and (int(sink_node_id) in matched_components_df['id'].values):
                # Update der component_id in der issues.csv Datei
                issues_df.loc[issues_df['id'] == int(source_node_id), 'component_id'] = sink_node_id
            else:
                if int(source_node_id) not in issues_df['id'].values:
                    print(f"Warnung: source_node_id {source_node_id} nicht in issues.csv gefunden.")
                if int(sink_node_id) not in matched_components_df['id'].values:
                    print(f"Warnung: sink_node_id {sink_node_id} nicht in matched_components.csv gefunden. Resultiert in NaN.")

    # Aktualisierte issues.csv Datei speichern
    issues_df.to_csv(issues_csv_path, sep=';', index=False)

    print("Updates wurden durchgeführt. Bitte überprüfen Sie die CSV-Datei.")

if __name__ == "__main__":
    main()
