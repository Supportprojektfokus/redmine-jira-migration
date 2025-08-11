import csv

# Pfade zu den CSV-Dateien
users_csv_path = '../matched_users_semicolon.csv'
issues_csv_path = '../issues.csv'

# Lese die Benutzer-Mappings
def read_users_mapping(users_csv_path):
    users_mapping = {}
    with open(users_csv_path, 'r', encoding='utf-8') as csvfile:
        reader = csv.DictReader(csvfile, delimiter=';')
        for row in reader:
            users_mapping[row['userName']] = row['id']
    return users_mapping

# Aktualisiere die issues.csv basierend auf Benutzer-Mappings
def update_issues_with_user_ids(issues_csv_path, users_mapping):
    updated_issues = []
    with open(issues_csv_path, 'r', encoding='utf-8') as csvfile:
        reader = csv.DictReader(csvfile, delimiter=';')
        for row in reader:
            # Überprüfe jede relevante Spalte und ersetze durch die 'id', falls vorhanden
            for column in ['reporter', 'assignee', 'creator']:
                if row[column] in users_mapping:
                    row[column] = users_mapping[row[column]]
            updated_issues.append(row)

    # Schreibe die aktualisierten Daten zurück in die issues.csv
    with open(issues_csv_path, 'w', newline='', encoding='utf-8') as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=reader.fieldnames, delimiter=';')
        writer.writeheader()
        writer.writerows(updated_issues)

# Führe die Funktionen aus
users_mapping = read_users_mapping(users_csv_path)
update_issues_with_user_ids(issues_csv_path, users_mapping)
