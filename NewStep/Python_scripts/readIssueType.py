import xml.etree.ElementTree as ET

def list_unique_issuetypes(xml_path):
   try:
       tree = ET.parse(xml_path)
       root = tree.getroot()
       issuetypes = set()
       
       for issuetype in root.findall('.//issuetype'):
           if issuetype.text:
               issuetypes.add(issuetype.text.strip())
       
       print("Unique issuetypes:")
       for itype in sorted(issuetypes):
           print(itype)
           
   except Exception as e:
       print(f"Error: {e}")

xml_path = 'D:/ULTRASAT.xml'
list_unique_issuetypes(xml_path)