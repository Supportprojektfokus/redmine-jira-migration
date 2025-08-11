import xml.etree.ElementTree as ET


def list_unique_labels(xml_path):
   try:
       tree = ET.parse(xml_path)
       root = tree.getroot()
       unique_labels = set()
       
       for labels_elem in root.findall('.//labels'):
           if labels_elem.text:
               # Split auf Komma, da Labels durch Komma getrennt sind
               labels = labels_elem.text.split(',')
               # Füge bereinigte Labels zum Set hinzu
               unique_labels.update(label.strip() for label in labels)
       
       print("Unique labels:")
       for label in sorted(unique_labels):
           print(label)
           
   except Exception as e:
       print(f"Error: {e}")

xml_path = 'D:/ULTRASAT.xml'
list_unique_labels(xml_path)