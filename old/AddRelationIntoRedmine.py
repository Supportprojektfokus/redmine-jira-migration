import pandas as pd
import requests

def read_api_key(file_path):
    with open(file_path, 'r') as file:
        return file.read().strip()

def create_issue_relation(issue_id_from, issue_id_to, relation_type, api_key, redmine_url):
    url = f"{redmine_url}/issues/{issue_id_from}/relations.json"
    headers = {
        "X-Redmine-API-Key": api_key,
        "Content-Type": "application/json"
    }
    data = {
        "relation": {
            "issue_to_id": issue_id_to,
            "relation_type": relation_type
        }
    }
    response = requests.post(url, headers=headers, json=data)
    if response.status_code == 201:
        print(f"Relation '{relation_type}' zwischen Ticket #{issue_id_from} und Ticket #{issue_id_to} erfolgreich erstellt.")
    else:
        print(f"Fehler beim Erstellen der Relation: {response.status_code}, Antwort: {response.text}")

api_key_file_path = './api_key.txt'
api_key = read_api_key(api_key_file_path)
redmine_url = "http://localhost:3000"

mapped_issue_link_type_path = '../mapped_IssueLinkType.csv'
mapped_issue_link_type_df = pd.read_csv(mapped_issue_link_type_path, sep=';')

# Definiere die Relationstypen, die du erstellen möchtest
relation_types = ['blocks', 'duplicates', 'relates']

# Gehe durch die Relationstypen und finde den entsprechenden Schlüssel aus der CSV
for relation_type in relation_types:
    try:
        key_value = mapped_issue_link_type_df[mapped_issue_link_type_df['linkname'].str.lower() == relation_type]['key'].iloc[0]
    except IndexError:
        print(f"Kein Schlüssel für die Relation '{relation_type}' gefunden.")
        continue
    
    links_df_path = '../matched_issue_links.csv'
    links_df = pd.read_csv(links_df_path, sep=';', dtype=str)
    filtered_links_df = links_df[links_df['linktype'] == str(key_value)]
    
    for index, row in filtered_links_df.iterrows():
        create_issue_relation(row['source'], row['destination'], relation_type, api_key, redmine_url)
