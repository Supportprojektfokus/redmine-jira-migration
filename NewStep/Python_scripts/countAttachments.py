import xml.etree.ElementTree as ET

def count_issue_tags(xml_path):
    try:
        # XML-Datei einlesen und parsen
        tree = ET.parse(xml_path)
        root = tree.getroot()

        # Alle attachment/item-Tags finden
        issue_tags = root.findall(".//issue/attachment/item")

        # Anzahl der Tags ermitteln
        count = len(issue_tags)
        print(f"Die Anzahl der <attachment/item>-Tags in der Datei ist: {count}")
        return count

    except ET.ParseError as e:
        print(f"Fehler beim Parsen der XML-Datei: {e}")
    except FileNotFoundError:
        print(f"Die Datei {xml_path} wurde nicht gefunden.")
    except Exception as e:
        print(f"Ein unerwarteter Fehler ist aufgetreten: {e}")

# Pfad zur XML-Datei
xml_path = 'D:/ULTRASAT.xml'
count_issue_tags(xml_path)