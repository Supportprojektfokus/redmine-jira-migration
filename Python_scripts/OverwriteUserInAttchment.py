import pandas as pd

# Pfade zu den CSV-Dateien
attachments_csv_path = "../matched_attachments.csv"
user_association_csv_path = "../matched_users_semicolon.csv"

# Lese die matched_user_association.csv Datei ein, um die Zuordnung von userName zu id zu erstellen
def read_user_association_mapping(user_association_csv_path):
    user_association_df = pd.read_csv(user_association_csv_path, sep=';', dtype=str)
    user_association_df.columns = user_association_df.columns.str.strip()  # Entfernt Leerzeichen in Spaltennamen
    user_association_mapping = pd.Series(user_association_df.id.values, index=user_association_df.userName).to_dict()
    return user_association_mapping

# Aktualisiere die matched_attachments.csv basierend auf den gefundenen Zuordnungen
def update_matched_attachments(attachments_csv_path, user_association_mapping):
    attachments_df = pd.read_csv(attachments_csv_path, sep=';', dtype=str)
    attachments_df.columns = attachments_df.columns.str.strip()  # Entfernt Leerzeichen in Spaltennamen
    attachments_df['author'] = attachments_df['author'].str.strip()  # Entfernt Leerzeichen in der 'author'-Spalte
    attachments_df['author'] = attachments_df['author'].map(user_association_mapping).fillna(attachments_df['author'])
    
    # Schreibe die aktualisierten Daten zurück in die matched_attachments.csv
    attachments_df.to_csv(attachments_csv_path, index=False, sep=';')

# Führe die Funktionen aus
user_association_mapping = read_user_association_mapping(user_association_csv_path)
update_matched_attachments(attachments_csv_path, user_association_mapping)

print("Aktualisierung abgeschlossen. Überprüfe die 'matched_attachments.csv' für die aktualisierten Werte.")
