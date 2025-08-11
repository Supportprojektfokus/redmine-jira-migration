import os
import shutil

def clean_output_directory():
    base_dir = os.path.dirname(__file__)
    output_dir = os.path.join(base_dir, "output")
    
    try:
        # Prüfe ob das Verzeichnis existiert
        if os.path.exists(output_dir):
            print(f"Lösche Inhalt von: {output_dir}")
            
            # Lösche alle Dateien im Verzeichnis
            for filename in os.listdir(output_dir):
                file_path = os.path.join(output_dir, filename)
                try:
                    if os.path.isfile(file_path):
                        os.unlink(file_path)
                        print(f"Gelöscht: {filename}")
                    elif os.path.isdir(file_path):
                        shutil.rmtree(file_path)
                        print(f"Gelöschtes Verzeichnis: {filename}")
                except Exception as e:
                    print(f'Fehler beim Löschen von {filename}: {e}')
                    
            print("Bereinigung abgeschlossen")
        else:
            print(f"Verzeichnis existiert nicht: {output_dir}")
            
    except Exception as e:
        print(f"Fehler beim Bereinigen des Output-Verzeichnisses: {e}")

if __name__ == "__main__":
    clean_output_directory()