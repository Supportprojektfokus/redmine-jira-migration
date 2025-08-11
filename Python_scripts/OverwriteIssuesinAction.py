import pandas as pd

# Pfade zu den CSV-Dateien
issues_csv_path = "../issues.csv"
matched_actions_csv_path = "../matched_actions.csv"

# Lese die issues.csv Datei ein, um die Zuordnung von id zu new_id zu erstellen
def read_issues_mapping(issues_csv_path):
    issues_df = pd.read_csv(issues_csv_path, sep=';', dtype=str)
    issues_df.columns = issues_df.columns.str.strip()  # Entfernt Leerzeichen in Spaltennamen
    issues_mapping = pd.Series(issues_df.new_id.values, index=issues_df.id).to_dict()
    return issues_mapping

# Aktualisiere die matched_actions.csv basierend auf den gefundenen Zuordnungen
def update_matched_actions(matched_actions_csv_path, issues_mapping):
    actions_df = pd.read_csv(matched_actions_csv_path, sep=';', dtype=str)
    actions_df.columns = actions_df.columns.str.strip()  # Entfernt Leerzeichen in Spaltennamen
    actions_df['issue'] = actions_df['issue'].str.strip()  # Entfernt Leerzeichen in der 'issue'-Spalte
    actions_df['issue'] = actions_df['issue'].map(issues_mapping).fillna(actions_df['issue'])
    
    # Schreibe die aktualisierten Daten zurück in die matched_actions.csv
    actions_df.to_csv(matched_actions_csv_path, index=False, sep=';')

# Führe die Funktionen aus
issues_mapping = read_issues_mapping(issues_csv_path)
update_matched_actions(matched_actions_csv_path, issues_mapping)

print("Aktualisierung abgeschlossen. Überprüfe die 'matched_actions.csv' für die aktualisierten Werte.")
