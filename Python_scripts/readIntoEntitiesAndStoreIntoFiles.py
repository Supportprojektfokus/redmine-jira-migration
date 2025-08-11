import subprocess
from tqdm import tqdm

# Liste der Skriptpfade
scripts = [
    "Issue.py",
    "readStatusAndStoreIntoFile.py",
    "readTypeAndStoreIntoFile.py",
    "readPriorityAndStoreIntoFile.py",
    "readUserAndStoreIntoFile.py",
    "readCommentAndStoreIntoFile.py",
    "project.py",
    "readUserAssociationAndStoreIntoFile.py",
    "readLabelAndStoreIntoFile.py",
    "readIssueLinkAndStoreIntoFile.py",
    "readAttachmentAndStoreIntoFile.py",
    "readComponentAndStoreIntoFile.py",
    "readIssueLinkTypeAndStoreIntoFile.py"
]

# Anzeige der Liste der Skriptpfade
print("Liste der Skriptpfade:")
for script in scripts:
    print(script)

def delete_last_lines(n=2):
    """Löscht die letzten n Zeilen in der Konsole."""
    for _ in range(n):
        print("\033[A\033[K\033[A", end='')

# Jedes Skript automatisch ausführen
pbar = tqdm(total=len(scripts), desc="Ausführen der Skripte", position=0)
for script in scripts:
    try:
        # Unterdrückt die Standardausgabe und Fehlerausgabe während der Ausführung
        subprocess.run(["python", script], check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        delete_last_lines()  # Löscht die letzten zwei Zeilen (für den Fortschrittsbalken)
        pbar.update(1)  # Aktualisiert den Fortschrittsbalken
    except subprocess.CalledProcessError as e:
        print(f"Fehler beim Ausführen von {script}: {e}")
        break
    except Exception as e:
        print(f"Ein unerwarteter Fehler ist aufgetreten: {e}")
        break
pbar.close()
