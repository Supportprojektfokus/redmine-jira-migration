import requests
import csv

def add_ticket_status(name, redmine_url, api_key):
    data = {
        "issue_status": {
            "name": name
        }
    }
    headers = {
        "X-Redmine-API-Key": api_key,
        "Content-Type": "application/json"
    }
    response = requests.post(f"{redmine_url}/issue_statuses.json", json=data, headers=headers)
    if response.status_code == 201:
        print(f"Ticket-Status '{name}' erfolgreich hinzugefügt.")
    else:
        print(f"Fehler beim Hinzufügen des Ticket-Status '{name}': {response.status_code} - {response.text}")

def main(csv_file_path, redmine_url, api_key):
    with open(csv_file_path, mode='r', encoding='utf-8') as file:
        csv_reader = csv.DictReader(file, delimiter=';')
        for row in csv_reader:
            add_ticket_status(row['name'], redmine_url, api_key)

if __name__ == "__main__":
    # Ersetzen Sie diese Pfade und Werte mit Ihren tatsächlichen Daten
    csv_file_path = 'C:/Users/Heribert/Redmine_Desy/matched_status.csv'
    redmine_url = 'http://localhost:3000'
    api_key = 'cf8300debe25bfa80a560b6ffbe5a0320ba8b054'
    
    main(csv_file_path, redmine_url, api_key)
