import pymysql

db_config = {
    'host': 'localhost',
    'user': 'redmine',
    'password': 'admin',
    'database': 'redmine',
    'port': 3307
}

try:
    connection = pymysql.connect(**db_config)
    print("Verbindung erfolgreich!")
except Exception as e:
    print(f"Fehler bei der Verbindung: {e}")
