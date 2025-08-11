import subprocess

# Liste der Skriptpfade
scripts = [
    "clean_output.py",
    "addAdminHGAUser.py",
    "UpdateDatabaseCharset.py",
    "addSubTask.py",
    "putLabelsInDatabase.py",
    "putComponentsInDatabase.py",
    "readUsers.py",
    "readuser2.py",
    "compareUser.py"
]

# Anzeige der Liste der Skriptpfade
print("Liste der Skriptpfade:")
for script in scripts:
    print(script)

# Jedes Skript automatisch ausführen
for script in scripts:
    try:
        # Skript ausführen und die Ausgaben unterdrücken
        subprocess.run(["python", script], check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        print(f"{script} erfolgreich ausgeführt.")
    except subprocess.CalledProcessError as e:
        print(f"Fehler beim Ausführen von {script}: {e}")
        break
    except Exception as e:
        print(f"Ein unerwarteter Fehler ist aufgetreten: {e}")
        break

print("Alle Skripte wurden verarbeitet.")
