import hashlib

def calculate_sha256(file_path):
    """ Berechnet den SHA-256 Hash für eine gegebene Datei. """
    sha256_hash = hashlib.sha256()
    try:
        with open(file_path, "rb") as f:
            # Lesen und Aktualisieren des Hash in Chunks von 4K
            for byte_block in iter(lambda: f.read(4096), b""):
                sha256_hash.update(byte_block)
        return sha256_hash.hexdigest()
    except FileNotFoundError:
        print("Datei nicht gefunden!")
        return None

# Beispiel für die Verwendung der Funktion
file_path = "C:/Users/Heribert/Redmine_Desy/redmine-data/2023/10/66056.image-2023-10-18-10-33-16-035.png"
hash_wert = calculate_sha256(file_path)
print("SHA-256 Hash-Wert der Datei:", hash_wert)
