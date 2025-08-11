import xml.etree.ElementTree as ET

def list_unique_priorities(xml_path):
   try:
       tree = ET.parse(xml_path)
       root = tree.getroot()
       statuses = set()
       
       for status in root.findall('.//priority'):
           if status.text:
               statuses.add(status.text.strip())
       
       print("Unique priorities:")
       for status in sorted(statuses):
           print(status)
           
   except Exception as e:
       print(f"Error: {e}")

xml_path = 'D:/ULTRASAT.xml'
list_unique_priorities(xml_path)