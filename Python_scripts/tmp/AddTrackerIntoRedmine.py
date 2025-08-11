import requests
import csv

# Setzen der Redmine-URL und des persönlichen API-Schlüssels
redmine_url = "http://localhost:3000"
api_key = 'cf8300debe25bfa80a560b6ffbe5a0320ba8b054'

# Header für die Authentifizierung und den Content-Type
headers = {
    "X-Redmine-API-Key": api_key,
    "Content-Type": "application/json"
}

# Funktion zum Hinzufügen eines Trackers in Redmine
def add_tracker_to_redmine(name):
    # Tracker-Daten vorbereiten
    data = {
        "tracker": {
            "name": name,
            "default_status_id": 1  # Angenommen, der Status-ID 1 existiert
        }
    }
    response = requests.post(f"{redmine_url}/trackers.json", headers=headers, json=data)
    if response.status_code == 201:
        print(f"Tracker '{name}' erfolgreich hinzugefügt.")
    else:
        print(f"Fehler beim Hinzufügen des Trackers '{name}': {response.status_code} - {response.text}")

# Funktion zum Lesen der Tracker-Namen aus der CSV-Datei und Hinzufügen der Tracker
def read_trackers_and_add(csv_file_path):
    with open(csv_file_path, mode='r', encoding='utf-8') as file:
        reader = csv.DictReader(file, delimiter=';', quotechar='"') 
        for row in reader:
            add_tracker_to_redmine(row['name'])

# Hauptausführung
if __name__ == "__main__":
    csv_file_path = "C:/Users/Heribert/Redmine_Desy/matched_type.csv"  # Pfad zur CSV-Datei anpassen
    read_trackers_and_add(csv_file_path)
