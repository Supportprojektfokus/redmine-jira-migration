import os
import pymysql
import hashlib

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

def calculate_sha256(file_path):
    """ Berechnet den SHA-256 Hash für eine gegebene Datei. """
    sha256_hash = hashlib.sha256()
    try:
        with open(file_path, "rb") as f:
            for byte_block in iter(lambda: f.read(4096), b""):
                sha256_hash.update(byte_block)
        return sha256_hash.hexdigest()
    except FileNotFoundError:
        print("Datei nicht gefunden!")
        return None

def update_attachments():
    connection = pymysql.connect(**db_config)
    try:
        with connection.cursor() as cursor:
            # Abfragen der benötigten Daten aus der Datenbank
            sql = "SELECT id, disk_filename, created_on FROM attachments WHERE disk_directory IS NULL"
            cursor.execute(sql)
            attachments = cursor.fetchall()

            for attachment in attachments:
                if attachment['created_on']:
                    # Erstellung des Pfadstrings
                    year = attachment['created_on'].year
                    month = attachment['created_on'].strftime('%m')
                    pathstring = f"{year}/{month}"

                    # Konstruieren des korrekten Verzeichnispfades
                    disk_directory = os.path.join(r'..\redmine-data', pathstring)

                    # Vollständiger Pfad zur Datei
                    original_filename = attachment['disk_filename']
                    modified_filename = original_filename.replace(" ", "_").replace(",", "_").replace(";", "_").replace("%", "_").replace("(", "_").replace(")", "_").replace("#", "_").replace("&amp;", "_").replace("°", "_")

                    file_path = os.path.join(disk_directory, modified_filename)

                    print(f"pfad: {file_path}")

                    # Hash-Wert berechnen
                    hash_wert = calculate_sha256(file_path)
                    if hash_wert:
                        # Speichern des Hash-Werts und des modifizierten Dateinamens
                        update_sql = "UPDATE attachments SET digest = %s, disk_directory = %s, disk_filename = %s WHERE id = %s"
                        cursor.execute(update_sql, (hash_wert, pathstring, modified_filename, attachment['id']))

            # Änderungen in der Datenbank speichern
            connection.commit()

    except Exception as e:
        print(f"Ein Fehler ist aufgetreten: {e}")
    finally:
        connection.close()

if __name__ == "__main__":
    update_attachments()
