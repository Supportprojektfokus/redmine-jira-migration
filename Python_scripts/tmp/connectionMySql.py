import pymysql.cursors

# Verbindungskonfiguration
config = {
    'host': 'localhost',  # Die Adresse, unter der der MySQL-Server erreichbar ist
    'user': 'redmine',  # Der Benutzername für die Datenbank
    'password': 'admin',  # Das Passwort für die Datenbank
    'database': 'redmine',  # Der Name der Datenbank
    'port': 3307,  # Der Port, auf den die Verbindung erfolgen soll
    'cursorclass': pymysql.cursors.DictCursor
}

connection = None

try:
    connection = pymysql.connect(**config)
    with connection.cursor() as cursor:
        cursor.execute("SELECT VERSION()")
        version = cursor.fetchone()
        print(f"Datenbankversion: {version['VERSION()']}")
except pymysql.err.OperationalError as e:
    print(f"Verbindungsfehler: {e}")
finally:
    if connection:
        connection.close()
