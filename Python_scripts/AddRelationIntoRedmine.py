import requests
import pandas as pd
from tqdm import tqdm  # Importiere tqdm für die Progressbar
from difflib import get_close_matches  # Für die Ähnlichkeitsprüfung
import logging  # Für das Logging

# Logging-Konfiguration
logging.basicConfig(filename='relation_creation.log', level=logging.INFO, 
                    format='%(asctime)s:%(levelname)s:%(message)s')

def read_api_key(file_path):
    with open(file_path, 'r') as file:
        api_key = file.read().strip()
    print(f"API-Schlüssel aus {file_path} gelesen.")
    return api_key

# API-Schlüssel und URL konfigurieren
api_schluessel_pfad = './api_key.txt'
api_schluessel = read_api_key(api_schluessel_pfad)
redmine_url = "http://localhost:3000"
print("Redmine URL konfiguriert.")

# CSV-Daten für IssueLinkType und matched issue links einlesen
print("Lese CSV-Dateien...")
mapped_issue_link_type_df = pd.read_csv('../mapped_IssueLinkType.csv', sep=';')
print("mapped_IssueLinkType.csv erfolgreich gelesen.")
matched_issue_links_df = pd.read_csv('../matched_issue_links.csv', sep=';')
print("matched_issue_links.csv erfolgreich gelesen.")

# Funktion zum Erstellen von Issue-Relationen in Redmine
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
        logging.info(f"Erfolgreich Relation erstellt: {relation_type} von Issue {issue_id_from} zu {issue_id_to}.")
        return True  # Gibt True zurück, wenn die Erstellung erfolgreich war
    else:
        error_message = response.json().get("errors", [])
        if response.status_code == 422:
            if "This relation would create a circular dependency" in error_message:
                print(f"Zirkuläre Abhängigkeit erkannt bei Relation '{relation_type}' zwischen Issue {issue_id_from} und {issue_id_to}.")
                logging.warning(f"Zirkuläre Abhängigkeit erkannt bei Relation '{relation_type}' zwischen Issue {issue_id_from} und {issue_id_to}.")
                # Versuche, den Relationstyp automatisch zu ändern
                alternative_type = find_alternative_relation_type(relation_type)
                if alternative_type:
                    print(f"Versuche, stattdessen '{alternative_type}' zu verwenden.")
                    return create_issue_relation(issue_id_from, issue_id_to, alternative_type, api_key, redmine_url)
            else:
                print(f"Fehler beim Erstellen der Relation: {response.status_code}, Antwort: {response.text}")
                logging.error(f"Fehler beim Erstellen der Relation: {relation_type} von Issue {issue_id_from} zu {issue_id_to} - {response.text}")
        return False

# Liste der bekannten gültigen Relationstypen in Redmine
valid_relation_types = ['blocks', 'blocked', 'relates', 'duplicates', 'duplicated', 'precedes', 'follows', 'copied_to', 'copied_from']

# Funktion zur Erkennung des ähnlichsten Relationstyps
def find_closest_relation_type(input_type):
    input_type = input_type.lower()
    if input_type in valid_relation_types:
        return input_type
    
    closest_matches = get_close_matches(input_type, valid_relation_types, n=1, cutoff=0.6)
    if closest_matches:
        best_match = closest_matches[0]
        print(f"Verwende '{best_match}' anstelle von '{input_type}'")
        logging.info(f"Verwende '{best_match}' anstelle von '{input_type}'")
        return best_match
    else:
        print(f"Kein ähnlicher Relationstyp für '{input_type}' gefunden. Überspringe diesen.")
        logging.warning(f"Kein ähnlicher Relationstyp für '{input_type}' gefunden.")
        return None

# Funktion zur Ermittlung einer alternativen Relation bei zirkulärer Abhängigkeit
def find_alternative_relation_type(current_type):
    alternatives = {
        'blocks': ['blocked', 'relates'],
        'blocked': ['blocks', 'relates'],
        'precedes': ['follows', 'relates'],
        'follows': ['precedes', 'relates']
        # Weitere Alternativen können hier hinzugefügt werden
    }
    return alternatives.get(current_type.lower(), [])

# Durchlaufe die Relationstypen, die du in Redmine erstellen möchtest
relation_typen = ['Blocks', 'Duplicate', 'Relates']

for relation_typ in relation_typen:
    print(f"Verarbeite Relationstyp: {relation_typ}")
    if relation_typ in mapped_issue_link_type_df['linkname'].values:
        key_value = mapped_issue_link_type_df[mapped_issue_link_type_df['linkname'] == relation_typ]['id'].iloc[0]
        
        # Filtere die Einträge für den aktuellen Relationstyp
        filtered_links_df = matched_issue_links_df[matched_issue_links_df['linktype'] == key_value]
        
        for index, row in tqdm(filtered_links_df.iterrows(), total=filtered_links_df.shape[0], desc=f"Relationen erstellen ({relation_typ})"):
            issue_id_from = int(row['source'])
            issue_id_to = int(row['destination'])
            success = create_issue_relation(issue_id_from, issue_id_to, relation_typ.lower(), api_schluessel, redmine_url)
            
            # Wenn die Relation fehlgeschlagen ist, finde den richtigen Relationstyp
            if not success:
                correct_relation_typ = find_closest_relation_type(relation_typ)
                if correct_relation_typ:
                    create_issue_relation(issue_id_from, issue_id_to, correct_relation_typ, api_schluessel, redmine_url)
    else:
        print(f"Kein Schlüsselwert für den Relationstyp '{relation_typ}' gefunden.")
        print(f"Verfügbare Relationstypen in der CSV-Datei sind: {mapped_issue_link_type_df['linkname'].tolist()}")
        logging.warning(f"Kein Schlüsselwert für den Relationstyp '{relation_typ}' gefunden.")
