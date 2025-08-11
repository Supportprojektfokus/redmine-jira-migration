import requests
import pandas as pd

# Funktion zum Lesen des API-Schlüssels
def read_api_key(file_path):
    with open(file_path, 'r') as file:
        return file.read().strip()

# Lese den 'jira_subtask_link' Key aus der Datei 'mapped_IssueLinkType.csv'
mapped_issue_link_type_df = pd.read_csv('../mapped_IssueLinkType.csv', sep=';')
subtask_key = mapped_issue_link_type_df[mapped_issue_link_type_df['linkname'] == 'jira_subtask_link']['id'].iloc[0]

# Lese alle Links, die als Subtasks markiert sind, aus 'matched_issue_links.csv'
links_df = pd.read_csv('../matched_issue_links.csv', sep=';', dtype=str)
filtered_links_df = links_df[links_df['linktype'] == str(subtask_key)]

# Setze den Pfad zur API-Schlüsseldatei und lese den API-Schlüssel
api_key_file_path = './api_key.txt'
api_key = read_api_key(api_key_file_path)

# Redmine URL und Header für die API-Anfrage
redmine_url = "http://localhost:3000"
headers = {
    "X-Redmine-API-Key": api_key,
    "Content-Type": "application/json"
}

# Funktion zum Aktualisieren des parent_issue_id eines Tickets
def make_subticket(master_id, slave_id):
    url = f"{redmine_url}/issues/{slave_id}.json"
    data = {"issue": {"parent_issue_id": master_id}}
    response = requests.put(url, headers=headers, json=data)
    if response.status_code == 204:
        print(f"Ticket #{slave_id} erfolgreich zu einem Subticket von #{master_id} gemacht.")
    else:
        print(f"Fehler beim Aktualisieren des Tickets #{slave_id}: {response.status_code}")

# Gehe durch alle gefilterten Links und aktualisiere die Tickets entsprechend
for index, row in filtered_links_df.iterrows():
    make_subticket(row['source'], row['destination'])
