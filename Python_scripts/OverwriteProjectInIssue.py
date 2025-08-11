import pandas as pd

# Pfad zur CSV-Datei
issues_csv_path = '../issues.csv'

# CSV-Datei einlesen
issues_df = pd.read_csv(issues_csv_path, sep=';')

# 'project'-Spalte mit dem Wert 1 überschreiben
issues_df['project'] = 1

# Speichere die aktualisierte issues.csv
issues_df.to_csv(issues_csv_path, index=False, sep=';')
