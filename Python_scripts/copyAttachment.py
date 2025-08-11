import os
import shutil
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

def find_file(root_folder, filename):
    for root, dirs, files in os.walk(root_folder):
        if filename in files:
            return os.path.join(root, filename)
    return None

def create_directory(path):
    if not os.path.exists(path):
        os.makedirs(path)

def copy_file(src, dest):
    shutil.copy2(src, dest)

def process_attachments():
    connection = pymysql.connect(**db_config)
    try:
        with connection.cursor() as cursor:
            sql = "SELECT disk_filename, created_on FROM attachments"
            cursor.execute(sql)
            results = cursor.fetchall()

            for row in results:
                disk_filename = row['disk_filename']
                created_on = row['created_on']
                if created_on:
                    year = created_on.year
                    month = created_on.strftime('%m')  # format month as zero-padded decimal number

                    # Pfad, in dem die Dateien gesucht werden
                    search_path = 'D:\\ultrasat-attachments'
                    file_path = find_file(search_path, disk_filename)

                    if file_path:
                        # Zielordner konstruieren
                        year_folder = os.path.join('C:\\Users\\Heribert\\Redmine_Desy\\redmine-data', str(year))
                        month_folder = os.path.join(year_folder, month)
                        
                        # Erstelle Jahr und Monatsordner, falls nicht vorhanden
                        create_directory(year_folder)
                        create_directory(month_folder)

                        # Kopiere die Datei in den entsprechenden Ordner
                        destination_path = os.path.join(month_folder, disk_filename)
                        copy_file(file_path, destination_path)
                        print(f"Datei {disk_filename} kopiert nach {destination_path}")

    except Exception as e:
        print(f"Ein Fehler ist aufgetreten: {e}")
    finally:
        connection.close()

if __name__ == "__main__":
    process_attachments()