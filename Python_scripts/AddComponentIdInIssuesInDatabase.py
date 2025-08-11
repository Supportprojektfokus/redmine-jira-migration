import pandas as pd
import pymysql
from sqlalchemy import create_engine, text

def main():
    # Pfade zu den Dateien
    issues_csv_path = '../issues.csv'
    matched_components_csv_path = '../matched_components.csv'
    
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
    
    # Versuchen Sie, die CSV-Dateien mit den relevanten Spalten zu lesen
    try:
        issues_df = pd.read_csv(issues_csv_path, sep=';', usecols=['new_id', 'component_id'], on_bad_lines='skip')
        matched_components_df = pd.read_csv(matched_components_csv_path, sep=';', usecols=['id', 'new_id'], on_bad_lines='skip')
        print("Issues DataFrame:")
        print(issues_df.head())
        print("Matched Components DataFrame:")
        print(matched_components_df.head())
    except Exception as e:
        print(f"Ein Fehler ist aufgetreten beim Lesen der CSV-Dateien: {e}")
        return
    
    # Matching durchführen
    try:
        merged_df = issues_df.merge(matched_components_df, left_on='component_id', right_on='id')
        print("Merged DataFrame:")
        print(merged_df.head())
    except Exception as e:
        print(f"Ein Fehler ist aufgetreten beim Zusammenführen der DataFrames: {e}")
        return
    
    # Aktualisieren der Datenbank
    try:
        with engine.begin() as connection:  # Use begin to manage transactions
            for index, row in merged_df.iterrows():
                new_id = row['new_id_x']
                category_id = row['new_id_y']
                update_query = text("""
                    UPDATE issues 
                    SET category_id = :category_id 
                    WHERE id = :new_id AND category_id IS NULL
                """)
                result = connection.execute(update_query, {'category_id': category_id, 'new_id': new_id})
        print("Datenbank erfolgreich aktualisiert.")
    except Exception as e:
        print(f"Ein Fehler ist aufgetreten beim Aktualisieren der Datenbank: {e}")

if __name__ == "__main__":
    main()
