import xml.etree.ElementTree as ET

def count_duedate_tags(xml_path):
    try:
        # XML-Datei einlesen und parsen
        tree = ET.parse(xml_path)
        root = tree.getroot()
        
        # Alle <duedate>-Tags finden
        duedate_tags = root.findall(".//duedate")
        
        # Anzahl der Tags ermitteln
        count = len(duedate_tags)
        print(f"Die Anzahl der <duedate>-Tags in der Datei ist: {count}")
        
        # Optional: Auch die duedate-Werte ausgeben
        print("\nBeispiele für <duedate>-Werte:")
        for i, duedate in enumerate(duedate_tags[:5]):  # Zeige maximal 5 Beispiele
            print(f"  {i+1}. {duedate.text}")
        
        if count > 5:
            print(f"  ... und {count - 5} weitere")
            
        # Anzahl der issues mit duedate zählen
        issues_with_duedate = root.findall(".//issue[duedate]")
        issues_count = len(root.findall(".//issue"))
        print(f"\nAnzahl der Issues mit <duedate>: {len(issues_with_duedate)} von {issues_count} ({len(issues_with_duedate)/issues_count*100:.1f}%)")
        
        return count
    except ET.ParseError as e:
        print(f"Fehler beim Parsen der XML-Datei: {e}")
    except FileNotFoundError:
        print(f"Die Datei {xml_path} wurde nicht gefunden.")
    except Exception as e:
        print(f"Ein unerwarteter Fehler ist aufgetreten: {e}")

# Pfad zur XML-Datei
xml_path = 'D:/ULTRASAT.xml'
count_duedate_tags(xml_path)