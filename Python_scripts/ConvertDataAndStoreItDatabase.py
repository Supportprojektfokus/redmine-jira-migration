import subprocess

# Neue Liste der Skriptpfade
scripts = [
    "AddProjectIntoRedmine.py",
    "AddStatusIntoDatabase.py",
    "AddTrackerIntoDatabase.py",
    "AddPriorityIntoDatabase.py",  
    "AddUserIntoRedmine.py",
    "OverwriteUserId.py",
    "OverwriteUserinIssue.py",
    "OverwriteType.py",
    "OverwriteTypeInIssue.py",
    "OverwritePriorities.py",
    "OverwritePrioritiesInIssue.py",
    "OverwriteStatus.py",
    "OverwriteStatusInIssue.py",
    "OverwriteProjectInIssue.py",
    "CleanupIssue.py"
]


# Jedes Skript automatisch ausführen
for script in scripts:
    try:
        subprocess.run(["python", script], check=True)
        print(f"Skript {script} wurde erfolgreich ausgeführt.")
    except subprocess.CalledProcessError as e:
        print(f"Fehler beim Ausführen von {script}: {e}")
        break  # Beendet die Schleife, wenn ein Skript mit einem Fehler endet
    except Exception as e:
        print(f"Ein unerwarteter Fehler ist aufgetreten: {e}")
        break
