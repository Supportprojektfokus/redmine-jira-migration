import requests
import csv
import os
import json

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

# Function to read the CSV file and create users
def read_and_create_users(file_path):
    temp_file_path = file_path + ".tmp"
    with open(file_path, mode='r', newline='', encoding='utf-8') as file, \
            open(temp_file_path, mode='w', newline='', encoding='utf-8') as temp_file:
        reader = csv.DictReader(file, delimiter=';')
        fieldnames = reader.fieldnames + ['id'] if 'id' not in reader.fieldnames else reader.fieldnames
        writer = csv.DictWriter(temp_file, fieldnames=fieldnames, delimiter=';')
        writer.writeheader()
        for row in reader:
            user_id = create_user(row['userName'], row['firstName'], row['lastName'], row['emailAddress'], row['userName'])
            if user_id:
                row['id'] = user_id
            writer.writerow(row)
    os.replace(temp_file_path, file_path)
    print("CSV file updated with new user IDs.")

# Function to create a new user in Redmine
def create_user(login, firstname, lastname, mail, password):
    user_data = {
        "user": {
            "login": login,
            "firstname": firstname,
            "lastname": lastname,
            "mail": mail,
            "password": password,
            "must_change_passwd": True 
        }
    }
    response = requests.post(f"{redmine_url}/users.json", headers=headers, data=json.dumps(user_data))
    if response.status_code == 201:
        user_id = response.json()['user']['id']
        print(f"User created with ID: {user_id}")
        return user_id
    else:
        print(f"Error creating user: {response.status_code}")
        print(response.text)
        return None

# Main execution
if __name__ == "__main__":
    csv_file_path = "../matched_users_semicolon.csv"  # Path to the CSV file
    read_and_create_users(csv_file_path)
