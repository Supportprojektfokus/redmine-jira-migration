import pandas as pd
import re
import csv

# Pfade zu den Dateien
xml_file_path = '../Diverses/entities.xml'  
users_csv_path = '../matched_users_semicolon.csv'  
issues_csv_path = '../issues.csv'  # CSV-Pfad anpassen
output_csv_path = '../matched_user_association.csv'  

# Usernames und Issue IDs aus CSV-Dateien lesen
users_df = pd.read_csv(users_csv_path, delimiter=';')
issues_df = pd.read_csv(issues_csv_path, delimiter=';')

usernames = set(users_df['userName'])
issue_ids = set(issues_df['id'].astype(str))

# XML-Datei lesen und verarbeiten
with open(xml_file_path, 'r', encoding='utf-8') as file:
    content = file.read()

# Regex, um <UserAssociation>-Nodes zu finden, die den Kriterien entsprechen
pattern = re.compile(r'<UserAssociation sourceName="([^"]+)" sinkNodeId="([^"]+)" sinkNodeEntity="Issue" associationType="WatchIssue" created="([^"]+)"/>')

matches = pattern.findall(content)

# Gefundene Daten in eine neue CSV-Datei schreiben
with open(output_csv_path, 'w', newline='', encoding='utf-8') as csvfile:
    writer = csv.writer(csvfile, delimiter=';')
    writer.writerow(['sourceName', 'sinkNodeId', 'associationType', 'created'])  # Kopfzeile

    for sourceName, sinkNodeId, created in matches:
        if sourceName in usernames and sinkNodeId in issue_ids:
            writer.writerow([sourceName, sinkNodeId, 'WatchIssue', created])

print("Verarbeitung abgeschlossen. Daten wurden in die CSV-Datei geschrieben.")
