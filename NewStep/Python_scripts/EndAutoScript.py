import subprocess

# Liste der Skriptpfade
scripts = [
    "putCommentIntoDatabase.py",
    "addHashAttachment.py",
    "replaceJiraKeyInIssues.py",
    "replaceJiraKeyInJournals.py",
    "putWatcherInDatabase.py",
    "addHashAttachment.py",
    "CheckAttachments.py",
    "checkDoublesByAttachments.py",
    "checkissueLink.py",
    "checkTaggings.py",
    "checkComponents.py"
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
