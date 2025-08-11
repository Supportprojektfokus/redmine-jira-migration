import csv

# Pfade zu den CSV-Dateien
users_csv_path = '../matched_users_semicolon.csv'
actions_csv_path = '../matched_actions.csv'  

# Lese die Benutzer-Mappings
def read_users_mapping(users_csv_path):
    users_mapping = {}
    with open(users_csv_path, 'r', encoding='utf-8') as csvfile:
        reader = csv.DictReader(csvfile, delimiter=';')
        for row in reader:
            users_mapping[row['userName']] = row['id']
    return users_mapping

# Aktualisiere die matched_actions.csv basierend auf Benutzer-Mappings
def update_actions_with_user_ids(actions_csv_path, users_mapping):
    updated_actions = []
    with open(actions_csv_path, 'r', encoding='utf-8') as csvfile:
        reader = csv.DictReader(csvfile, delimiter=';')
        for row in reader:
            # Überprüfe jede relevante Spalte und ersetze durch die 'id', falls vorhanden
            for column in ['author', 'updateauthor']: 
                if row[column] in users_mapping:
                    row[column] = users_mapping[row[column]]
            updated_actions.append(row)

    # Schreibe die aktualisierten Daten zurück in die matched_actions.csv
    with open(actions_csv_path, 'w', newline='', encoding='utf-8') as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=reader.fieldnames, delimiter=';')
        writer.writeheader()
        writer.writerows(updated_actions)

# Führe die Funktionen aus
users_mapping = read_users_mapping(users_csv_path)
update_actions_with_user_ids(actions_csv_path, users_mapping)
