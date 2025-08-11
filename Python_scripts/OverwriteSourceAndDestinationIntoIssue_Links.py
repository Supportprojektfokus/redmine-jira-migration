import pandas as pd

# Pfade zu den CSV-Dateien
issues_csv_path = "../issues.csv"
matched_issue_links_csv_path = "../matched_issue_links.csv"

# Lese die issues.csv Datei ein, um die Zuordnung von id zu new_id zu erstellen
def read_issues_mapping(issues_csv_path):
    issues_df = pd.read_csv(issues_csv_path, sep=';', dtype=str)
    # Erstelle ein Mapping von 'id' zu 'new_id'
    issues_mapping = issues_df.set_index('id')['new_id'].to_dict()
    return issues_mapping

# Lese die matched_issue_links.csv Datei und aktualisiere 'source' und 'destination' basierend auf dem Mapping
def update_issue_links(matched_issue_links_csv_path, issues_mapping):
    issue_links_df = pd.read_csv(matched_issue_links_csv_path, sep=';', dtype=str)
    # Aktualisiere 'source' und 'destination' mit 'new_id' aus dem Mapping, falls vorhanden
    issue_links_df['source'] = issue_links_df['source'].map(issues_mapping).fillna(issue_links_df['source'])
    issue_links_df['destination'] = issue_links_df['destination'].map(issues_mapping).fillna(issue_links_df['destination'])
    # Speichere die aktualisierte DataFrame zurück in die matched_issue_links.csv
    issue_links_df.to_csv(matched_issue_links_csv_path, index=False, sep=';')

# Führe die Funktionen aus
issues_mapping = read_issues_mapping(issues_csv_path)
update_issue_links(matched_issue_links_csv_path, issues_mapping)

print("Aktualisierung der 'matched_issue_links.csv' abgeschlossen.")
