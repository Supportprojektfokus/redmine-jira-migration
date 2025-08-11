import pandas as pd
import pymysql.cursors

# Datenbankverbindungsinformationen (angepasst basierend auf Ihrer Bereitstellung)
db_config = {
    'host': 'localhost',
    'user': 'redmine',
    'password': 'admin',
    'database': 'redmine',
    'port': 3307,
    'charset': 'utf8mb4',
    'cursorclass': pymysql.cursors.DictCursor
}

# CSV-Datei einlesen
user_association_csv_path = '../matched_user_association.csv'  
user_association_df = pd.read_csv(user_association_csv_path, delimiter=';')

# Stellen Sie sicher, dass 'pymysql' installiert ist
try:
    # Verbindung zur Datenbank herstellen
    connection = pymysql.connect(**db_config)
    
    with connection.cursor() as cursor:
        # Durchlaufen jeder Zeile im DataFrame
        for _, row in user_association_df.iterrows():
            # SQL-Befehl zum Einfügen der Daten in die Tabelle 'watchers'
            sql = """
            INSERT INTO watchers (watchable_type, watchable_id, user_id) 
            VALUES ('Issue', %s, %s)
            """
            # 'watchable_id' ist 'sinkNodeId' und 'user_id' ist 'sourceName'
            cursor.execute(sql, (row['sinkNodeId'], row['sourceName']))
    
    # Änderungen in der Datenbank speichern
    connection.commit()
except Exception as e:
    print(f"Ein Fehler ist aufgetreten: {e}")
finally:
    # Verbindung zur Datenbank schließen
    if connection:
        connection.close()
