import requests
import json
import csv
import os

# Set the Redmine URL and your personal API key
redmine_url = "http://localhost:3000"
# Lese den API-Schlüssel aus einer Datei
def read_api_key(file_path):
    with open(file_path, 'r') as file:
        return file.read().strip()  

# Setze den Pfad zur API-Schlüsseldatei
api_key_file_path = './api_key.txt'
api_key = read_api_key(api_key_file_path)


# Headers for authentication and content type
headers = {
    "X-Redmine-API-Key": api_key,
    "Content-Type": "application/json"
}

# Function to read the CSV file and create projects
def read_and_create_projects(file_path):
    with open(file_path, mode='r', newline='', encoding='utf-8') as file:
        reader = csv.DictReader(file, delimiter=';')
        project_info = next(reader, None)  # Read the first project info
        if project_info:
            print(f"Reading CSV file... Name is: {project_info['name']}, Key is: {project_info['key']}")
            identifier = project_info['key'].lower()
            name = project_info['name']
            description = project_info['description']
            # Attempt to create the project in Redmine
            project_id = create_project(name, identifier, description)
            if project_id:
                # If project created, update the CSV file
                update_csv_file(file_path, project_id)

# Function to create a new project in Redmine
def create_project(name, identifier, description):
    project_data = {
        "project": {
            "name": name,
            "identifier": identifier,
            "description": description,
            "is_public": True
        }
    }
    response = requests.post(f"{redmine_url}/projects.json", headers=headers, data=json.dumps(project_data))
    if response.status_code == 201:
        project_id = response.json()['project']['id']
        print(f"Project created with ID: {project_id}")
        return project_id
    else:
        print(f"Error creating project: {response.status_code}")
        print(response.text)
        return None

# Function to directly update the ID in the first line of the CSV file
def update_csv_file(file_path, new_project_id):
    rows = []
    with open(file_path, mode='r', newline='', encoding='utf-8') as file:
        reader = csv.reader(file, delimiter=';')
        rows = list(reader)
        rows[1][0] = str(new_project_id)  # Update the ID in the first row

    with open(file_path, mode='w', newline='', encoding='utf-8') as file:
        writer = csv.writer(file, delimiter=';')
        writer.writerows(rows)
    print("CSV file updated with the new project ID.")

# Main execution
if __name__ == "__main__":
    csv_file_path = "../project_13504.csv"  # Path to the CSV file
    read_and_create_projects(csv_file_path)
