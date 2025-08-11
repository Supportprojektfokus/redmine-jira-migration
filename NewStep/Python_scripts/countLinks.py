import xml.etree.ElementTree as ET

def count_issuelinks_tags(xml_path):
    try:
        # XML-Datei einlesen und parsen
        tree = ET.parse(xml_path)
        root = tree.getroot()

        # Alle <issuelinks>-Tags finden
        issuelinks_tags = root.findall(".//issuelinks/item")

        # Anzahl der Tags ermitteln
        count = len(issuelinks_tags)
        print(f"Die Anzahl der <issuelinks>-Tags in der Datei ist: {count}")
        return count

    except ET.ParseError as e:
        print(f"Fehler beim Parsen der XML-Datei: {e}")
    except FileNotFoundError:
        print(f"Die Datei {xml_path} wurde nicht gefunden.")
    except Exception as e:
        print(f"Ein unerwarteter Fehler ist aufgetreten: {e}")

# Pfad zur XML-Datei
xml_path = 'D:/ULTRASAT.xml'
count_issuelinks_tags(xml_path)