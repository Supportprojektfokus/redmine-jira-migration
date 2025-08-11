import pandas as pd

# Pfade zu den CSV-Dateien
issues_csv_path = '../issues.csv'
matched_status_csv_path = '../matched_status.csv'

# CSV-Dateien einlesen
issues_df = pd.read_csv(issues_csv_path, sep=';')
matched_status_df = pd.read_csv(matched_status_csv_path, sep=';')

# Erstelle ein Mapping von id zu new_id aus matched_status.csv
status_id_mapping = pd.Series(matched_status_df.new_id.values,index=matched_status_df.id).to_dict()

# Aktualisiere die 'status'-Spalte in issues.csv basierend auf dem Mapping
issues_df['status'] = issues_df['status'].map(status_id_mapping).fillna(issues_df['status'])

# Speichere die aktualisierte issues.csv
issues_df.to_csv(issues_csv_path, index=False, sep=';')
