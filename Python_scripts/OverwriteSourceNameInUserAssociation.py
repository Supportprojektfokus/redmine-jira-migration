import pandas as pd

# Pfade zu den Dateien
matched_users_path = '../matched_users_semicolon.csv'
matched_user_association_path = '../matched_user_association.csv'

# Lese die CSV-Dateien ein
users_df = pd.read_csv(matched_users_path, delimiter=';')
associations_df = pd.read_csv(matched_user_association_path, delimiter=';')

# Führe einen Merge durch, um die entsprechende 'id' für 'sourceName' zu finden
merged_df = associations_df.merge(users_df, left_on='sourceName', right_on='userName', how='left')

# Ersetze 'sourceName' im associations_df mit der 'id' aus 'users_df', falls vorhanden
associations_df['sourceName'] = merged_df['id'].fillna(associations_df['sourceName'])

# Entferne die zusätzlichen Spalten, die durch den Merge hinzugefügt wurden
associations_df = associations_df[['sourceName', 'sinkNodeId', 'associationType', 'created']]

# Speichere das aktualisierte DataFrame in die gleiche CSV-Datei, um sie zu überschreiben
associations_df.to_csv(matched_user_association_path, index=False, sep=';')

print(f"Die Datei {matched_user_association_path} wurde erfolgreich aktualisiert.")
