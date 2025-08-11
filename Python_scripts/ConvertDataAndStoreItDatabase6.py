import subprocess

# Neue Liste der Skriptpfade
scripts = [
    "replaceJiraKeyInIssues.py",
    "replaceJiraKeyInJournals.py",
    "replaceJiraKeyInWikiContents.py",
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
