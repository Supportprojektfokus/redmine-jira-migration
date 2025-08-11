import xml.etree.ElementTree as ET

def list_unique_status(xml_path):
    try:
        tree = ET.parse(xml_path)
        root = tree.getroot()
        statuses = set()
        
        for status in root.findall('.//status'):
            if status.text:
                statuses.add(status.text.strip())
        
        print("Unique status:")
        for s in sorted(statuses):
            print(s)
            
    except Exception as e:
        print(f"Error: {e}")

xml_path = 'D:/ULTRASAT.xml'
list_unique_status(xml_path)