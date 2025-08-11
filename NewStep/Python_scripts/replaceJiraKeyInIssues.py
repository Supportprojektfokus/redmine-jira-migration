import pymysql
import re
import pandas as pd
import os
from datetime import datetime

# Base directory und Pfade
base_dir = os.path.dirname(__file__)
output_csv_path = os.path.join(base_dir, "output", "issue_mapping.csv")
output_log_path = os.path.join(base_dir, "output", "replaceJirakeyInIssue.txt")

def log_message(message, output_path):
    """Schreibt Meldungen in eine Datei"""
    try:
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        with open(output_path, 'a', encoding='utf-8') as f:
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            f.write(f"[{timestamp}] {message}\n")
    except Exception as e:
        print(f"Fehler beim Schreiben ins Log: {e}")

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

def replace_jira_references():
    # CSV-Datei einlesen
    log_message(f"Lese CSV-Datei von {output_csv_path}...", output_log_path)
    try:
        issues_df = pd.read_csv(output_csv_path, sep=';')
        log_message("CSV-Datei erfolgreich geladen.", output_log_path)
    except Exception as e:
        log_message(f"Fehler beim Laden der CSV-Datei: {e}", output_log_path)
        return

    # Verbindung zur Datenbank herstellen
    try:
        connection = pymysql.connect(**db_config)
        log_message("Datenbankverbindung hergestellt.", output_log_path)
    except pymysql.MySQLError as e:
        log_message(f"Fehler bei der Verbindung zur Datenbank: {e}", output_log_path)
        return

    try:
        with connection.cursor() as cursor:
            sql = "SELECT id, description FROM issues"
            cursor.execute(sql)
            results = cursor.fetchall()
            log_message(f"Anzahl der gefundenen Issues: {len(results)}", output_log_path)

            pattern = re.compile(r'\bULTRASAT-(\d{1,6})\b')

            for row in results:
                description = row['description']
                matches = pattern.findall(description)
                
                if matches:
                    issue_id = row['id']
                    updated_description = description
                    updated = False

                    for number in matches:
                        jira_key = f'ULTRASAT-{number}'
                        matched_row = issues_df[issues_df['XML Key'] == jira_key]
                        
                        if not matched_row.empty:
                            new_id = matched_row.iloc[0]['Issue ID']
                            if str(issue_id) != str(new_id):
                                new_reference = f'  ##{new_id}'
                                updated_description = updated_description.replace(jira_key, new_reference)
                                log_message(f"Issue ID: {issue_id} - {jira_key} -> {new_reference}", output_log_path)
                                updated = True

                    if updated:
                        update_sql = "UPDATE issues SET description = %s WHERE id = %s"
                        try:
                            cursor.execute(update_sql, (updated_description, issue_id))
                            connection.commit()
                            log_message(f"Beschreibung für Issue ID {issue_id} aktualisiert", output_log_path)
                        except pymysql.MySQLError as e:
                            log_message(f"Fehler beim Aktualisieren von Issue ID {issue_id}: {e}", output_log_path)
                            connection.rollback()

    except Exception as e:
        log_message(f"Ein Fehler ist aufgetreten: {e}", output_log_path)
        
    finally:
        log_message("Schließe Datenbankverbindung...", output_log_path)
        connection.close()
        log_message("Datenbankverbindung geschlossen.", output_log_path)

if __name__ == "__main__":
    replace_jira_references()