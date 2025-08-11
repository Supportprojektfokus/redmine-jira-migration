import pandas as pd

# Pfad zu den CSV-Dateien
issues_csv = '../issues.csv'
matched_priorities_csv = '../matched_priorities.csv'

# CSV-Dateien lesen
issues_df = pd.read_csv(issues_csv, sep=';')  # Trennzeichen sind Semikolons
matched_priorities_df = pd.read_csv(matched_priorities_csv, sep=';')

# Verknüpfung (Join) der DataFrames
merged_df = issues_df.merge(matched_priorities_df, left_on='priority', right_on='id', how='left', suffixes=('', '_right'))

# 'priority'-Werte ersetzen, wenn eine Übereinstimmung gefunden wurde
try:
    issues_df['priority'] = merged_df['new_id'].fillna(issues_df['priority'])
except KeyError:
    print("Spalte 'new_id' nicht gefunden in merged_df.")
    # Optional: Standardverhalten festlegen, wenn 'new_id' fehlt
    issues_df['priority'] = issues_df['priority']  # Beispielsweise keinen Wechsel vornehmen

# Aktualisierten DataFrame speichern
issues_df.to_csv(issues_csv, index=False, sep=';')
