import xml.etree.ElementTree as ET

def list_unique_tags(xml_path):
    try:
        # XML-Datei einlesen und parsen
        tree = ET.parse(xml_path)
        root = tree.getroot()

        # Set zum Speichern einzigartiger Tags
        unique_tags = set()

        # Rekursive Funktion, um alle Tags zu sammeln
        def collect_tags(element):
            unique_tags.add(element.tag)
            for child in element:
                collect_tags(child)

        # Tags sammeln, beginnend vom Wurzelelement
        collect_tags(root)

        # Ausgabe der einzigartigen Tags
        print("Die einzigartigen Tags in der Datei sind:")
        for tag in sorted(unique_tags):
            print(tag)

        return unique_tags

    except ET.ParseError as e:
        print(f"Fehler beim Parsen der XML-Datei: {e}")
    except FileNotFoundError:
        print(f"Die Datei {xml_path} wurde nicht gefunden.")
    except Exception as e:
        print(f"Ein unerwarteter Fehler ist aufgetreten: {e}")

# Pfad zur XML-Datei
xml_path = 'D:/ULTRASAT.xml'
list_unique_tags(xml_path)
