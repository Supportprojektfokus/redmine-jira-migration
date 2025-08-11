import pandas as pd
import pymysql
import os
import re

def fetch_users_from_database(db_config):
    """Liest alle Benutzer aus der Redmine-Datenbank."""
    connection = pymysql.connect(**db_config)
    users = []

    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT id, firstname, lastname, login FROM users")
            for row in cursor.fetchall():
                users.append({
                    'DB ID': row['id'],
                    'DB Firstname': row['firstname'].lower(),
                    'DB Lastname': row['lastname'].lower(),
                    'DB Login': row['login'].lower()
                })
    finally:
        connection.close()

    return users

def insert_users_into_database(new_users, db_config):
    """Fügt neue Benutzer in die Redmine-Datenbank ein und erstellt ihre E-Mail-Adressen."""
    connection = pymysql.connect(**db_config)
    inserted_users = []

    try:
        with connection.cursor() as cursor:
            for user in new_users:
                # Erste Buchstaben groß schreiben
                firstname = user['CSV Firstname'].title()
                lastname = user['CSV Lastname'].title()
                
                cursor.execute(
                    """
                    INSERT INTO users (firstname, lastname, login, admin, status, auth_source_id, type)
                    VALUES (%s, %s, %s, %s, %s, %s, %s)
                    """,
                    (firstname, lastname, user['CSV Username'], 0, 1, 1, 'User')
                )
                connection.commit()
                user_id = cursor.lastrowid

                # E-Mail-Adresse einfügen
                cursor.execute(
                    """
                    INSERT INTO email_addresses (user_id, address, is_default, notify, created_on, updated_on)
                    VALUES (%s, %s, %s, %s, NOW(), NOW())
                    """,
                    (user_id, user['CSV EmailAddress'], 1, 1)
                )
                connection.commit()

                # Eingefügten Benutzer speichern
                inserted_users.append({
                    'DB ID': user_id,
                    'DB Firstname': user['CSV Firstname'],
                    'DB Lastname': user['CSV Lastname'],
                    'DB Login': user['CSV Username'],
                    'CSV Username': user['CSV Username'],
                    'CSV Firstname': user['CSV Firstname'],
                    'CSV Lastname': user['CSV Lastname'],
                    'CSV EmailAddress': user['CSV EmailAddress']
                })
    finally:
        connection.close()

    return inserted_users

def compare_csv_to_database(csv_path, db_users, output_path, db_config):
    """Vergleicht Benutzer aus der CSV-Datei mit der Datenbank und erstellt eine Ergebnis-CSV."""
    # CSV-Daten laden
    csv_data = pd.read_csv(csv_path, delimiter=';')

    # Überprüfen der Spaltennamen
    required_columns = ['username', 'firstName', 'lastName', 'emailAddress']
    for col in required_columns:
        if col not in csv_data.columns:
            raise ValueError(f"Fehlende Spalte in der CSV-Datei: {col}")

    # Normalisieren der Daten
    csv_data['firstName'] = csv_data['firstName'].str.lower()
    csv_data['lastName'] = csv_data['lastName'].str.replace(r'\[.*?\]', '', regex=True).str.lower()
    csv_data['username'] = csv_data['username'].str.lower()

    # print("CSV Data:")
    # print(csv_data[['firstName', 'lastName', 'username']])
    # print("\nDB Users:")
    # for user in db_users:
    #     print(f"{user['DB Firstname']} {user['DB Lastname']} ({user['DB Login']})")

    # Liste für Ergebnisse
    result_data = []
    new_users = []

    # Schritt 1: Benutzer aus der Datenbank mit CSV vergleichen
    for db_user in db_users:
        match = csv_data[(csv_data['firstName'] == db_user['DB Firstname']) & (csv_data['lastName'] == db_user['DB Lastname'])]
        if not match.empty:
            for _, row in match.iterrows():
                result_data.append({
                    'DB ID': db_user['DB ID'],
                    'DB Firstname': db_user['DB Firstname'],
                    'DB Lastname': db_user['DB Lastname'],
                    'DB Login': db_user['DB Login'],
                    'CSV Username': row['username'],
                    'CSV Firstname': row['firstName'],
                    'CSV Lastname': row['lastName'],
                    'CSV EmailAddress': row['emailAddress']
                })
        else:
            # Überprüfung mit username, falls kein Match über Vor- und Nachname
            match_by_username = csv_data[csv_data['username'] == db_user['DB Login']]
            if not match_by_username.empty:
                for _, row in match_by_username.iterrows():
                    result_data.append({
                        'DB ID': db_user['DB ID'],
                        'DB Firstname': db_user['DB Firstname'],
                        'DB Lastname': db_user['DB Lastname'],
                        'DB Login': db_user['DB Login'],
                        'CSV Username': row['username'],
                        'CSV Firstname': row['firstName'],
                        'CSV Lastname': row['lastName'],
                        'CSV EmailAddress': row['emailAddress']
                    })

    # Schritt 2: CSV-Benutzer hinzufügen, die kein Match hatten
    matched_csv_users = [f"{data['CSV Username']}" for data in result_data]
    for _, row in csv_data.iterrows():
        if row['username'] not in matched_csv_users:
            new_users.append({
                'CSV Username': row['username'],
                'CSV Firstname': row['firstName'],
                'CSV Lastname': row['lastName'],
                'CSV EmailAddress': row['emailAddress']
            })

    # Neue Benutzer in die Datenbank einfügen
    if new_users:
        inserted_users = insert_users_into_database(new_users, db_config)
        result_data.extend(inserted_users)

    # Ergebnisse in eine neue CSV schreiben
    output_columns = ['DB ID', 'DB Firstname', 'DB Lastname', 'DB Login', 'CSV Username', 'CSV Firstname', 'CSV Lastname', 'CSV EmailAddress']
    result_df = pd.DataFrame(result_data, columns=output_columns)
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    result_df.to_csv(output_path, index=False, sep=';')
    print(f"Vergleich abgeschlossen. Ergebnisse gespeichert in: {output_path}")

def main():
    # Konfiguration
    base_dir = os.path.dirname(__file__)  # Aktuelles Verzeichnis des Scripts
    csv_path = os.path.join(base_dir, "output", "project_users.csv")
    output_path = os.path.join(base_dir, "output", "comparison_results.csv")

    db_config = {
        'host': 'localhost',
        'user': 'redmine',
        'password': 'admin',
        'database': 'redmine',
        'port': 3307,
        'charset': 'utf8mb4',
        'cursorclass': pymysql.cursors.DictCursor
    }

    try:
        # Benutzer aus der Datenbank abrufen
        db_users = fetch_users_from_database(db_config)

        # Vergleich durchführen
        compare_csv_to_database(csv_path, db_users, output_path, db_config)

    except Exception as e:
        print(f"Ein Fehler ist aufgetreten: {str(e)}")

if __name__ == "__main__":
    main()
