import subprocess

# Neue Liste der Skriptpfade
scripts = [
    "AddIssueIntoDatabase.py",
    "CleanupAction.py",
    "OverwriteUserinAction.py",
    "OverwriteIssuesinAction.py",
    "AddActionIntoDatabase.py",
    "OverwriteSourceNameInUserAssociation.py",
    "OverwriteIssueInUserAssociation.py",
    "AddWatchersIntoDatabase.py",
    "OverwriteSourceAndDestinationIntoIssue_Links.py",
    "AddSubTicketsIntoRedmine.py",
    "AddRelationIntoRedmine.py",
    "OverwriteIssueInAttachments.py",
    "OverwriteUserInAttchment.py",
    "AddAttachmentIntoDatabase.py",
    "OverwriteComponent.py",
    "OverwriteIssueComponent.py",
    "AddComponentIntoDatabase.py",
    "AddComponentIdInIssuesInDatabase.py",
    "OverwriteIssueInAttachments.py",
    "OverwriteUserInAttchment.py",
    "AddAttachmentIntoDatabase.py",
    "copyAttachment.py",
    "copyAttachment2.py",
    "copyAttachment4.py",
    "addHashAttachment.py"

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
