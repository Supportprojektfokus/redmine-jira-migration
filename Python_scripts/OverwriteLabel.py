import pandas as pd

# Pfad zu den CSV-Dateien
issues_csv_path = '../issues.csv'
matched_label_csv_path = '../matched_label.csv'

try:
    # Lese issues.csv ein, wobei ';' als Trennzeichen angenommen wird
    issues_df = pd.read_csv(issues_csv_path, delimiter=';')
    # Lese matched_label.csv ein, ebenfalls mit ';' als Trennzeichen
    matched_label_df = pd.read_csv(matched_label_csv_path, delimiter=';')

    # Erstelle ein Dictionary aus der issues.csv zur Zuordnung von id zu new_id
    id_to_new_id = dict(zip(issues_df['id'], issues_df['new_id']))

    # Ersetze die 'issue' Werte in matched_label.csv basierend auf dem Dictionary
    matched_label_df['issue'] = matched_label_df['issue'].map(id_to_new_id)

    # Überprüfe, ob nach der Zuordnung 'issue' korrekt ersetzt wurde
    if matched_label_df['issue'].isnull().any():
        print("Warnung: Einige 'issue' Werte konnten nicht zugeordnet werden und sind jetzt null.")

    # Speichere die aktualisierte Datei
    matched_label_df.to_csv(matched_label_csv_path, index=False, sep=';')  # Stelle sicher, dass das gleiche Trennzeichen verwendet wird

    print("Die 'issue' Spalte in 'matched_label.csv' wurde erfolgreich mit 'new_id' aus 'issues.csv' aktualisiert.")
except Exception as e:
    print(f"Ein Fehler ist aufgetreten: {e}")
