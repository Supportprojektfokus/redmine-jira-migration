import re

# Pfad zur ursprünglichen XML-Datei
original_file_path = 'C:\\Users\\Heribert\\Redmine_Desy\\redmine-data\\entities.xml'
# Pfad, unter dem die bereinigte Datei gespeichert werden soll
cleaned_file_path = 'C:\\Users\\Heribert\\Redmine_Desy\\redmine-data\\entities1.xml'

# Funktion, um ungültige Zeichen zu entfernen
def remove_invalid_xml_chars(content):
    # Entferne Form Feed und alle anderen ungültigen XML 1.0 Zeichen
    # XML 1.0 gültige Zeichen: #x9 | #xA | #xD | [#x20-#xD7FF] | [#xE000-#xFFFD] | [#x10000-#x10FFFF] 
    # Hinweis: #x9 ist Tab, #xA ist Line Feed, #xD ist Carriage Return
    xml_1_0_valid_chars_pattern = re.compile(
        u'[\u0009\u000A\u000D\u0020-\uD7FF\uE000-\uFFFD\u10000-\u10FFFF]+'
    )
    return ''.join(xml_1_0_valid_chars_pattern.findall(content))

try:
    # Lese die Originaldatei als Text
    with open(original_file_path, 'r', encoding='utf-8') as file:
        content = file.read()
    
    # Bereinige den Inhalt
    cleaned_content = remove_invalid_xml_chars(content)
    
    # Schreibe den bereinigten Inhalt in eine neue Datei
    with open(cleaned_file_path, 'w', encoding='utf-8') as file:
        file.write(cleaned_content)
    
    print("Die Datei wurde bereinigt und unter '{}' gespeichert.".format(cleaned_file_path))

except Exception as e:
    print(f"Ein Fehler ist aufgetreten: {e}")
