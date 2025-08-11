import pandas as pd

# Pfade zu den CSV-Dateien
issues_csv_path = "../issues.csv"
matched_user_association_csv_path = "../matched_user_association.csv"

# Lese die issues.csv Datei ein, um die Zuordnung von id zu new_id zu erstellen
def read_issues_mapping(issues_csv_path):
    issues_df = pd.read_csv(issues_csv_path, sep=';', dtype=str)
    issues_df.columns = issues_df.columns.str.strip()  # Entfernt Leerzeichen in Spaltennamen
    issues_mapping = pd.Series(issues_df.new_id.values, index=issues_df.id).to_dict()
    return issues_mapping

# Aktualisiere die matched_user_association.csv basierend auf den gefundenen Zuordnungen
def update_matched_user_association(matched_user_association_csv_path, issues_mapping):
    user_association_df = pd.read_csv(matched_user_association_csv_path, sep=';', dtype=str)
    user_association_df.columns = user_association_df.columns.str.strip()  # Entfernt Leerzeichen in Spaltennamen
    user_association_df['sinkNodeId'] = user_association_df['sinkNodeId'].str.strip()  # Entfernt Leerzeichen in der 'sinkNodeId'-Spalte
    user_association_df['sinkNodeId'] = user_association_df['sinkNodeId'].map(issues_mapping).fillna(user_association_df['sinkNodeId'])
    
    # Schreibe die aktualisierten Daten zurück in die matched_user_association.csv
    user_association_df.to_csv(matched_user_association_csv_path, index=False, sep=';')

# Führe die Funktionen aus
issues_mapping = read_issues_mapping(issues_csv_path)
update_matched_user_association(matched_user_association_csv_path, issues_mapping)

print("Aktualisierung abgeschlossen. Überprüfe die 'matched_user_association.csv' für die aktualisierten Werte.")
