import pandas as pd
import pymysql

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

# Verbindung zur Datenbank herstellen
connection = pymysql.connect(**db_config)

# matched_issue_links.csv Datei einlesen
links_df = pd.read_csv('../matched_issue_links.csv', sep=';', dtype=str)

# Funktion, um die Hierarchie-Wurzel zu suchen
def search_hierarchy_root(source, links_df, visited=None):
    if visited is None:
        visited = set()
    if source in visited:
        # Zyklischer Verweis gefunden; beendet die Rekursion
        return source
    visited.add(source)
    root_candidate = links_df[links_df['destination'] == source]
    if not root_candidate.empty:
        return search_hierarchy_root(root_candidate.iloc[0]['source'], links_df, visited)
    return source

# Funktion zum Aktualisieren der Einträge in der Datenbank
def update_issues_in_db(row):
    master_id = row['source']
    slave_id = row['destination']
    root_id = search_hierarchy_root(master_id, links_df)
    
    try:
        with connection.cursor() as cursor:
            # Hier wird die lft und rgt Logik simplifiziert dargestellt. Für eine vollständige Nested Set Implementierung
            # müssen lft und rgt Werte der betroffenen Issues angepasst werden.
            sql = """
            UPDATE issues
            SET parent_id = %s, root_id = %s, lft = lft + 1, rgt = rgt + 1
            WHERE id = %s
            """
            cursor.execute(sql, (master_id, root_id, slave_id))
        connection.commit()
    except Exception as e:
        print(f"Ein Fehler ist aufgetreten: {e}")

# Jede Zeile in der DataFrame durchgehen und die Update-Funktion aufrufen
links_df.apply(update_issues_in_db, axis=1)

# Datenbankverbindung schließen
connection.close()

print("Datenbankaktualisierung abgeschlossen.")
