import pandas as pd
import pymysql
from sqlalchemy import create_engine, text, exc

def main():
    # Pfade zu den Dateien
    matched_components_csv_path = '../matched_components.csv'
    project_csv_path = '../project_13504.csv'
    
    # Datenbankkonfiguration
    db_config = {
        'host': 'localhost',
        'user': 'redmine',
        'password': 'admin',
        'database': 'redmine',
        'port': 3307,
        'charset': 'utf8mb4'
    }
    
    # SQLAlchemy-Engine für die Datenbankverbindung
    engine = create_engine(f"mysql+pymysql://{db_config['user']}:{db_config['password']}@"
                           f"{db_config['host']}:{db_config['port']}/{db_config['database']}?charset=utf8mb4")
    
    # CSV-Dateien lesen
    try:
        components_df = pd.read_csv(matched_components_csv_path, sep=';')
        project_df = pd.read_csv(project_csv_path, sep=';')
        project_id = project_df['id'].iloc[0]
    except Exception as e:
        print("Fehler beim Lesen der CSV-Dateien:", e)
        return
    
    # Neue Spalte für die Datenbank-ID vorbereiten
    components_df['new_id'] = None
    
    # Daten in der Datenbank speichern und ID aktualisieren
    with engine.connect() as connection:
        try:
            for index, row in components_df.iterrows():
                # Beschränken der Länge des Namens auf 60 Zeichen
                name = row['name'][:60]
                
                # SQL-Befehl zum Einfügen der Daten
                insert_query = text("INSERT INTO issue_categories (project_id, name, assigned_to_id) VALUES (:project_id, :name, :assigned_to_id)")
                values = {'project_id': project_id, 'name': name, 'assigned_to_id': row['lead']}
                result = connection.execute(insert_query, values)
                new_id = result.lastrowid
                
                # Speichern der neuen ID in der DataFrame
                components_df.at[index, 'new_id'] = new_id
            # Änderungen commiten
            connection.commit()
        except exc.SQLAlchemyError as e:
            print("Fehler beim Einfügen in die Datenbank:", e)
            connection.rollback()
    
    # Aktualisierte CSV-Datei speichern
    try:
        components_df.to_csv(matched_components_csv_path, sep=';', index=False)
        print("Datenbank wurde aktualisiert und CSV-Datei gespeichert.")
    except Exception as e:
        print("Fehler beim Speichern der CSV-Datei:", e)

if __name__ == "__main__":
    main()
