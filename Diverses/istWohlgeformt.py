from lxml import etree

file_path = 'C:\\Users\\Heribert\\Redmine_Desy\\redmine-data\\entities1.xml'

try:
    # Der recover-Modus versucht, mit dem Parsen fortzufahren und Fehler zu sammeln, anstatt bei der ersten Begegnung zu stoppen.
    parser = etree.XMLParser(recover=True)
    tree = etree.parse(file_path, parser)
    # Zugriff auf die Fehlerliste, die während des Parsens gesammelt wurde
    for error in parser.error_log:
        print(f"Fehler in Zeile {error.line}, Spalte {error.column}: {error.message}")
    print("Das Parsen wurde abgeschlossen, aber die Datei enthält möglicherweise Fehler.")
except etree.XMLSyntaxError as e:
    print("Schwerwiegender Fehler beim Parsen der XML-Datei.")
    print(f"Fehlerdetails: {e}")
