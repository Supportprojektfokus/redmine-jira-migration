import pymysql
from datetime import datetime

# Datenbankkonfiguration
db_config = {
    'host': 'localhost',
    'user': 'redmine',
    'password': 'admin',
    'database': 'redmine',
    'port': 3307,
    'charset': 'utf8mb4',
    'cursorclass': pymysql.cursors.DictCursor
}

# Benutzerinformationen
def insert_user():
    user_data = {
        'login': 'hga',
        'hashed_password': 'a9c18f401b61ec2d517eaa3b5dc33b6056c31890',
        'firstname': 'heribert',
        'lastname': 'Gasparoli',
        'admin': 1,
        'status': 1,
        'last_login_on': '2024-12-15 11:02:41',
        'language': 'de',
        'auth_source_id': None,
        'created_on': '2023-09-06 11:41:12',
        'updated_on': '2024-01-12 09:27:23',
        'type': 'User',
        'mail_notification': 'all',
        'salt': '37a681ed7f386ea88ac1b1ef21d33953',
        'must_change_passwd': 0,
        'passwd_changed_on': '2024-01-12 09:27:23',
        'twofa_scheme': None,
        'twofa_totp_key': None,
        'twofa_totp_last_used_at': None,
        'rx_resources_type': 0,
        'twofa_required': 0
    }

    try:
        # Verbindung zur Datenbank herstellen
        connection = pymysql.connect(**db_config)

        with connection.cursor() as cursor:
            # SQL-Query vorbereiten
            sql_query = """
                INSERT INTO `users` (
                    `login`, `hashed_password`, `firstname`, `lastname`, `admin`, `status`, `last_login_on`, `language`,
                    `auth_source_id`, `created_on`, `updated_on`, `type`, `mail_notification`, `salt`,
                    `must_change_passwd`, `passwd_changed_on`, `twofa_scheme`, `twofa_totp_key`,
                    `twofa_totp_last_used_at`, `rx_resources_type`, `twofa_required`
                ) VALUES (
                    %(login)s, %(hashed_password)s, %(firstname)s, %(lastname)s, %(admin)s, %(status)s, %(last_login_on)s,
                    %(language)s, %(auth_source_id)s, %(created_on)s, %(updated_on)s, %(type)s, %(mail_notification)s,
                    %(salt)s, %(must_change_passwd)s, %(passwd_changed_on)s, %(twofa_scheme)s, %(twofa_totp_key)s,
                    %(twofa_totp_last_used_at)s, %(rx_resources_type)s, %(twofa_required)s
                )
            """

            # Query ausführen
            cursor.execute(sql_query, user_data)

            # Änderungen speichern
            connection.commit()
            print("Der Benutzer wurde erfolgreich eingefügt.")

    except pymysql.MySQLError as e:
        print(f"Ein Fehler ist aufgetreten: {e}")

    finally:
        # Verbindung schließen
        if connection:
            connection.close()

if __name__ == "__main__":
    insert_user()
