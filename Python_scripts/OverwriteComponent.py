import pandas as pd
import mysql.connector
from mysql.connector import Error

# Datenbankkonfiguration
db_config = {
    'host': 'localhost',
    'user': 'redmine',
    'password': 'admin',
    'database': 'redmine',
    'port': 3307,
    'charset': 'utf8mb4'
}

def get_user_id(login):
    try:
        connection = mysql.connector.connect(**db_config)
        cursor = connection.cursor()
        query = "SELECT id FROM users WHERE login = %s"
        cursor.execute(query, (login,))
        result = cursor.fetchone()
        cursor.close()
        connection.close()
        if result:
            return result[0]
        else:
            return None
    except Error as e:
        print(f"Fehler bei der Datenbankverbindung oder Abfrage: {e}")
        return None

def update_csv(csv_file_path):
    df = pd.read_csv(csv_file_path, sep=';')
    admin_id = get_user_id('admin')
    if admin_id is None:
        print("Fehler: Admin-Benutzer nicht gefunden.")
        return

    # Aktualisierung der 'lead' Spalte basierend auf vorhandenen Logins
    for index, row in df.iterrows():
        if pd.isna(row['lead']):
            df.at[index, 'lead'] = admin_id
        else:
            user_id = get_user_id(row['lead'])
            if user_id:
                df.at[index, 'lead'] = user_id
            else:
                print(f"Fehler: Benutzer '{row['lead']}' nicht gefunden.")
                return

    df.to_csv(csv_file_path, sep=';', index=False)
    print("CSV wurde erfolgreich aktualisiert.")

def main():
    csv_file_path = '../matched_components.csv'
    update_csv(csv_file_path)

if __name__ == "__main__":
    main()
