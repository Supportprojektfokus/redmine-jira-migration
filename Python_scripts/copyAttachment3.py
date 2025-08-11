import pymysql
import os
import shutil
import html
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

# Verbindung zur Datenbank herstellen
connection = pymysql.connect(**db_config)

try:
    with connection.cursor() as cursor:
        # Suche nach leeren 'digest' Einträgen in der Tabelle 'attachments'
        cursor.execute("SELECT id, disk_filename, disk_directory, created_on FROM attachments WHERE digest IS NULL OR digest = ''")
        attachments = cursor.fetchall()

        for attachment in attachments:
            original_filename = attachment['disk_filename']
            modified_filename = original_filename.replace(" ", "_").replace(",", "_").replace(";", "_").replace("%", "_").replace("(", "_").replace(")", "_").replace("#", "_").replace("&", "_").replace("°", "_").replace("–", "_")
            created_on = attachment['created_on']
            year = created_on.year
            month = created_on.month

            # Erstellung des Zielverzeichnisses
            target_directory = os.path.join(f"C:\\Users\\Heribert\\Redmine_Desy\\redmine-data", str(year), str(month).zfill(2))
            os.makedirs(target_directory, exist_ok=True)

            file_found = False

            # Suche der Datei in den Subverzeichnissen
            for root, dirs, files in os.walk("D:\\ultrasat-attachments\\ultrasat-attachments"):  # Angepasster Pfad
                if modified_filename in files:
                    file_found = True
                    source_file_path = os.path.join(root, modified_filename)
                    target_file_path = os.path.join(target_directory, modified_filename)
                    
                    # Datei kopieren und Ausgabe der Aktionen
                    shutil.copy2(source_file_path, target_file_path)
                    print(f"Searching in {root}")
                    print(f"File {modified_filename} found at {source_file_path} and copied to {target_file_path}")

                    # Update des 'disk_filename' in der Datenbank
                    cursor.execute("UPDATE attachments SET disk_filename = %s WHERE id = %s", (modified_filename, attachment['id']))
                    connection.commit()
                    print(f"Updated database with new filename {modified_filename} for ID {attachment['id']}")
                    break

finally:
    connection.close()

print("Script completed.")
