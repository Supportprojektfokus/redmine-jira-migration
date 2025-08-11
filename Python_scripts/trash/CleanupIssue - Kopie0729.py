import pandas as pd
import re
from tqdm import tqdm

# Fortschrittsbalken für pandas aktivieren
tqdm.pandas()

print("Starte das Skript...")

# Funktion, um doppelte Zeilenumbrüche außer in Tabellen hinzuzufügen
def double_line_breaks_except_tables(text):
    lines = text.split('\n')
    formatted_text = []
    for line in lines:
        if '|' in line:
            formatted_text.append(line)
        else:
            formatted_text.append('\n' + line)
    return ''.join(formatted_text)

# Funktion, um Benutzernamen durch @username zu ersetzen
def replace_usernames_with_mentions(text):
    usernames = re.findall(r'\[\~(.*?)\]', text)
    for username in usernames:
        text = text.replace(f"[~{username}]", f" @{username} ")
    return text

# Funktion, um Überschriften zu formatieren
def format_headlines(text):
    # Ersetze Überschriften, die nur ein '#' mit ein oder mehreren Leerzeichen davor haben, durch '###'
    text = re.sub(r'^\s+# (.*)', r'\n### \1', text, flags=re.MULTILINE)
    
    # Ersetze Überschriften, die mit 'h' und einer Zahl beginnen, durch entsprechende Markdown-Syntax
    text = re.sub(r'h(\d)\. (.*)', lambda m: '\n' + '#' * int(m.group(1)) + ' ' + m.group(2), text)
    return text

# Funktion, um Hyperlinks zu formatieren
def format_hyperlinks(text):
    return re.sub(r'\[(.*?)\|(.*?)\]', r'"\1":\2', text)

# Funktion, um einzeilige Tabellen zu formatieren
def format_single_line_table(match):
    content = match.group(1).strip()
    columns = [col.strip() for col in content.split('|') if col.strip()]
    formatted_table = '| ' + ' | '.join(columns) + ' |\n' + '| ' + ' | '.join(['---'] * len(columns)) + ' |'
    return '\n' + formatted_table + '\n'

# Funktion, um mehrzeilige Tabellen zu formatieren
def format_multiline_table(match):
    content = match.group(0).strip()
    rows = content.split('\n')
    if len(rows) == 1:
        return format_single_line_table(match)
    formatted_rows = ['| ' + ' | '.join(row.split('|')).strip() + ' |' for row in rows]
    return '\n' + '\n'.join(formatted_rows) + '\n'

# Funktion, um Tabellen zu formatieren
def format_tables(text):
    # Ersetze || durch |
    text = text.replace('||', '|')
    
   

    # Einzeilige Tabellen erkennen und formatieren
    text = re.sub(r'^\|([^\|]+)\|\s*$', format_single_line_table, text, flags=re.MULTILINE)
    
    # Mehrzeilige Tabellen erkennen und formatieren
    text = re.sub(r'((?:^\|[^\|]+\|\s*$\n?)+)', format_multiline_table, text, flags=re.MULTILINE)

 # Leerzeilen vor und nach Tabellen hinzufügen
    text = re.sub(r'(\S)\n\|', r'\1\n\n|', text)
    text = re.sub(r'\|\n(\S)', r'|\n\n\1', text)
    
    return text

# Funktion, um Listenelemente zu formatieren
def format_list_items(text):
    lines = text.split('\n')
    formatted_lines = []
    list_stack = []

    for line in lines:
        stripped_line = line.strip()
        if re.match(r'^\s*#\*', stripped_line):
            level = (len(line) - len(stripped_line)) // 2
            while list_stack and list_stack[-1] >= level:
                list_stack.pop()
            list_stack.append(level)
            formatted_lines.append(' ' * (level * 2) + '   - ' + stripped_line.lstrip('#* '))
        elif re.match(r'^\s*#', stripped_line):
            level = (len(line) - len(stripped_line)) // 2
            while list_stack and list_stack[-1] >= level:
                list_stack.pop()
            list_stack.append(level)
            formatted_lines.append(' ' * (level * 2) + '1. ' + stripped_line.lstrip('# '))
        else:
            while list_stack:
                list_stack.pop()
            formatted_lines.append(line)

    return '\n'.join(formatted_lines)

# Funktion, um nummerierte Listen zu formatieren
def format_numbered_lists(text):
    return format_list_items(text)

# Funktion, um Bilder zu formatieren
def format_images(text):
    return re.sub(r'!(.*?)\|width=\d+,height=\d+!', r'!\1!', text)

# Funktion, um Text kursiv zu formatieren
def format_italic_text(text):
    return re.sub(r'_([^_]+)_', r'*\1*', text)

# Funktion, um Text unterstrichen zu formatieren
def format_underline_text(text):
    return re.sub(r'\+([^\+]+)\+', r'_\1_', text)

# Funktion, um Zitate zu formatieren
def format_quote(text):
    # 1. Vor jeden {quote} eine neue Zeile einfügen
    text = re.sub(r'(\{quote\})', r'\n\1', text)
    
    # 2. Wenn vor {quote} Worte stehen und nach {quote} keine Wörter mehr stehen, wird {quote} gelöscht
    text = re.sub(r'(\w+)\s*\{quote\}\s*$', r'\1', text)
    
    # 3. Alle verbleibenden {quote} in > umwandeln
    text = text.replace("{quote}", ">")
    
    return text

# Funktion, um Unterlisten zu formatieren
def format_sublist(text):
    lines = text.split('\n')
    formatted_lines = []
    for line in lines:
        match = re.match(r'(\*{2,})(.*)', line)
        if match:
            asterisks, content = match.groups()
            formatted_lines.append(' ' * (len(asterisks) - 1) * 2 + '* ' + content.strip())
        else:
            formatted_lines.append(line)
    return '\n'.join(formatted_lines)

# Funktion, um den gesamten Text zu formatieren
def format_text_complete(text):
    text = double_line_breaks_except_tables(text)
    text = format_tables(text)
    # text = replace_usernames_with_mentions(text)
    # text = format_images(text)
    # text = format_list_items(text)
    # text = format_numbered_lists(text)
    # text = format_headlines(text)
    # text = format_italic_text(text)
    # text = format_underline_text(text)
    # text = format_quote(text)
    # text = format_sublist(text)
    return text

print("Lese CSV-Datei ein...")
issues_csv_path = '../issues.csv'
issues_df = pd.read_csv(issues_csv_path, sep=';', encoding='utf-8-sig')

print("Entferne CDATA und konvertiere zu String...")
issues_df['description'] = issues_df['description'].astype(str).str.replace('<![CDATA[', '', regex=False)
issues_df['description'] = issues_df['description'].astype(str).str.replace(']]>', '', regex=False)

print("Formatiere Beschreibungstexte...")
issues_df['description'] = issues_df['description'].progress_apply(lambda x: format_text_complete(x))

print("Speichere die aktualisierte CSV-Datei...")
issues_df.to_csv(issues_csv_path, index=False, sep=';', encoding='utf-8-sig')

print("Fertig!")
