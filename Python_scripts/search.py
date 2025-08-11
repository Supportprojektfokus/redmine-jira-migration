import os

def search_files(directory, substring):
    # Iteriere durch alle Dateien im angegebenen Verzeichnis
    for root, dirs, files in os.walk(directory):
        for file in files:
            # Nur .py-Dateien berücksichtigen
            if file.endswith('.py'):
                file_path = os.path.join(root, file)
                try:
                    with open(file_path, 'r', encoding='utf-8') as f:
                        for line_number, line in enumerate(f, 1):
                            if substring in line:
                                print(f'Gefunden in Datei: {file_path}, Zeile {line_number}: {line.strip()}')
                except Exception as e:
                    print(f'Fehler beim Lesen der Datei {file_path}: {e}')

if __name__ == "__main__":
    # Verzeichnis und Substring definieren
    directory_to_search = '.'  # aktuelles Verzeichnis
    substring_to_search = 'Nicht gefunden'
    
    # Suche starten
    search_files(directory_to_search, substring_to_search)
