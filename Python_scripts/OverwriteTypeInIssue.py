import csv

# Pfade zu den CSV-Dateien
types_csv_path = '../matched_type.csv'
issues_csv_path = '../issues.csv'

# Lese die Typ-Zuordnungen
def read_types_mapping(types_csv_path):
    types_mapping = {}
    with open(types_csv_path, mode='r', encoding='utf-8') as csvfile:
        reader = csv.DictReader(csvfile, delimiter=';')
        for row in reader:
            types_mapping[row['id']] = row['new_id']
    return types_mapping

# Aktualisiere die issues.csv basierend auf den Typ-Zuordnungen
def update_issues_with_new_ids(issues_csv_path, types_mapping):
    updated_issues = []
    with open(issues_csv_path, mode='r', encoding='utf-8') as csvfile:
        reader = csv.DictReader(csvfile, delimiter=';')
        for row in reader:
            if row['type'] in types_mapping:
                row['type'] = types_mapping[row['type']]
            updated_issues.append(row)

    # Schreibe die aktualisierten Daten zurück in die issues.csv
    with open(issues_csv_path, mode='w', newline='', encoding='utf-8') as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=reader.fieldnames, delimiter=';')
        writer.writeheader()
        writer.writerows(updated_issues)

# Führe die Funktionen aus
types_mapping = read_types_mapping(types_csv_path)
update_issues_with_new_ids(issues_csv_path, types_mapping)
