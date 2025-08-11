import pandas as pd
import re
from tqdm import tqdm

# Fortschrittsbalken für pandas aktivieren
tqdm.pandas()

CONVERSION_MARKER = '¶'

# Funktionen zum Konvertieren von verschiedenen Textformatierungen in Markdown

def convert_bold_text_to_markdown(text):
    # Fettformatierungen erkennen: **Bold Text**, __Bold Text__, +Bold Text+
    bold_patterns = [
        (r'^\t*\*\*(.*?)\*\*', '**'),  # **Bold Text** am Anfang der Zeile
        (r'^\t*__(.*?)__', '__'),      # __Bold Text__ am Anfang der Zeile
        (r'^\t*\+(.*?)\+', '**')       # +Bold Text+ am Anfang der Zeile
    ]
    
    for pattern, marker in bold_patterns:
        def replace_bold(match):
            return f"{marker}{match.group(1)}{marker}"
        text = re.sub(pattern, replace_bold, text, flags=re.MULTILINE)
    
    return text

def convert_italic_text_to_markdown(text):
    italic_pattern = r'^\t*\*(.*?)\*'  # Kursivschrift am Anfang der Zeile
    
    def replace_italic(match):
        return f"*{match.group(1)}*"
    
    return re.sub(italic_pattern, replace_italic, text, flags=re.MULTILINE)

def convert_italic_to_markdown(text):
    text = re.sub(r'(^|\t*)_([^_\n]+)_([^a-zA-Z0-9]|$)', lambda m: m.group(1) + '*' + m.group(2) + '*' + m.group(3), text)
    text = re.sub(r'\+\*(.*?)\*\+', r'**_\1_**', text)
    text = re.sub(r'\+(.*?)\+', r'**\1**', text)
    return text

def convert_images_to_markdown(text):
    def replace_image(match):
        # Hier wird das gefundene Bildformat durch das gewünschte Markdown-Format ersetzt
        return f'{CONVERSION_MARKER}![Image]({match.group(1).strip()})\n\n'

    # Regex für verschiedene Formate, angepasst um flexibler zu sein
    image_pattern = re.compile(r'!\s*([^|!]+?\.\w+)\s*(?:\|[^!]*?)?!', re.MULTILINE)


    return re.sub(image_pattern, replace_image, text)

def convert_blockquotes_to_markdown(text):
    lines = text.split('\n')
    formatted_lines = []
    in_quote = False
    
    for line in lines:
        if '{quote}' in line:
            parts = line.split('{quote}')
            if in_quote:
                if parts[0].strip():
                    formatted_lines.append('> ' + parts[0].strip())
                formatted_lines.append('')
                in_quote = False
            else:
                if parts[0].strip():
                    formatted_lines.append(parts[0].strip())
                if len(parts) > 1 and parts[1].strip():
                    formatted_lines.append('> ' + parts[1].strip())
                    in_quote = True
        elif in_quote:
            if line.strip():
                formatted_lines.append('> ' + line.strip())
            else:
                formatted_lines.append('>')
        else:
            formatted_lines.append(line.rstrip())
    
    while formatted_lines and not formatted_lines[-1].strip():
        formatted_lines.pop()
    
    return '\n'.join(formatted_lines)

def convert_code_blocks_to_markdown(text):
    code_block_pattern = re.compile(r'\{noformat\}(.*?)\{noformat\}', re.DOTALL | re.MULTILINE)
    
    def replace_code_block(match):
        return f"```\n{match.group(1).strip()}\n```"
    
    return re.sub(code_block_pattern, replace_code_block, text)

def convert_noformat_to_markdown(text):
    noformat_pattern = re.compile(r'\{noformat\}(.*?)\{noformat\}', re.DOTALL | re.MULTILINE)
    
    def replace_noformat(match):
        return f"```\n{match.group(1).strip()}\n```"
    
    return re.sub(noformat_pattern, replace_noformat, text)

def convert_unordered_lists_to_markdown(text):
    def replace_list(match):
        stars = match.group(1)
        content = match.group(2)
        if len(stars) == 1:
            return f'{CONVERSION_MARKER}- {content}'
        else:
            return f'{CONVERSION_MARKER}{"    " * (len(stars) - 1)}- {content}'

    pattern = r'^\s*(\*+)\s(.*)$'
    return re.sub(pattern, replace_list, text, flags=re.MULTILINE)

def convert_ordered_lists_to_markdown(text):
    lines = text.split('\n')
    converted_lines = []
    list_stack = []
    
    for line in lines:
        stripped_line = line.lstrip()
        indent_level = len(line) - len(stripped_line)
        
        if stripped_line.startswith('#'):
            level = len(stripped_line) - len(stripped_line.lstrip('#'))
            content = stripped_line.lstrip('#').strip()
            
            while len(list_stack) > level:
                list_stack.pop()
            while len(list_stack) < level:
                list_stack.append(0)
            
            list_stack[level-1] += 1
            
            markdown_item = '   ' * (level-1) + f'{list_stack[level-1]}. ' + content
            converted_lines.append(f'{CONVERSION_MARKER}{markdown_item}')
        else:
            list_stack = []
            converted_lines.append(line)
    
    return '\n'.join(converted_lines)

def convert_links_to_markdown(text):
    def convert_normal_link(match):
        alias = match.group(1) or ""
        url = match.group(2)
        if url.lower().startswith("www."):
            url = f"https://{url}"
        if not any(url.lower().startswith(prefix) for prefix in ["http", "https", "ftp"]):
            return f"{CONVERSION_MARKER}[{alias}|{url}]" if alias else f"{CONVERSION_MARKER}[{url}]"
        return f"{CONVERSION_MARKER}[{alias}]({url})" if alias else f"{CONVERSION_MARKER}<{url}>"

    def convert_mailto_link(match):
        alias = match.group(1) or ""
        email = match.group(2)
        if (alias == email) or (len(alias.strip()) == 0):
            return f"{CONVERSION_MARKER}<{email}>"
        else:
            return f"{CONVERSION_MARKER}[{alias}](mailto:{email})"

    def convert_attachment(match):
        return f"{CONVERSION_MARKER}[{match.group(1)}]({match.group(1)})"

    def convert_mention(match):
        return f"{CONVERSION_MARKER}@{match.group(1)}"

    # Convert normal links with alias
    text = re.sub(r'\[(.*?)\|(https?://.*?)\]', convert_normal_link, text)
    
    # Convert links without alias
    text = re.sub(r'\[(https?://.*?)\]', lambda m: f"{CONVERSION_MARKER}<{m.group(1)}>", text)
    
    # Convert mailto links
    text = re.sub(r'\[(.*?)\|mailto:(.*?)\]', convert_mailto_link, text)
    
    # Convert attachments
    text = re.sub(r'\[\^(.*?)\]', convert_attachment, text)
    
    # Convert mentions
    text = re.sub(r'\[~(?:accountid:)?(.*?)\]', convert_mention, text)

    return text


def convert_color_to_markdown(text):
    def replace_color(match):
        color = match.group(1)
        content = match.group(2)
        return f'<span style="color: {color};">{content}</span>'
    return re.sub(r'\{color:([^}]+)\}(.*?)\{color\}', replace_color, text)

def convert_headings_to_markdown(text):
    text = re.sub(r'(^|\n)h1\.?\s*(.*?)(\n|$)', f'\\1{CONVERSION_MARKER}# \\2\n', text, flags=re.MULTILINE)
    text = re.sub(r'(^|\n)h2\.?\s*(.*?)(\n|$)', f'\\1{CONVERSION_MARKER}## \\2\n', text, flags=re.MULTILINE)
    text = re.sub(r'(^|\n)h3\.?\s*(.*?)(\n|$)', f'\\1{CONVERSION_MARKER}### \\2\n', text, flags=re.MULTILINE)
    text = re.sub(r'(^|\n)h4\.?\s*(.*?)(\n|$)', f'\\1{CONVERSION_MARKER}#### \\2\n', text, flags=re.MULTILINE)
    text = re.sub(r'(^|\n)h5\.?\s*(.*?)(\n|$)', f'\\1{CONVERSION_MARKER}##### \\2\n', text, flags=re.MULTILINE)

    # Sicherstellen, dass vor und nach einer Überschrift eine Leerzeile steht
    text = re.sub(r'([^\n])(\n{CONVERSION_MARKER}#)', r'\1\n\2', text)
    text = re.sub(r'({CONVERSION_MARKER}#.*?)([^\n])', r'\1\n\2', text)
    
    return text

def convert_special_symbols(text):
    # Replace checkmarks (/), question marks (?), and crosses (x) with corresponding Unicode symbols
    text = text.replace('(/)', '✔️')
    text = text.replace('(?)', '❓')
    text = text.replace('(x)', '❌')
    text = text.replace('&apos;', "'")
    text = text.replace('&lt;', '<')
    text = text.replace('&gt;', '>')

    
    # Convert Jira emoticons to Markdown emojis
    emoticon_map = {
        '(y)': '👍',
        '(n)': '👎',
        ':)': '🙂',
        ':-)': '🙂',
        ':(': '😢',
        ':-(': '😢',
        ':D': '😃',
        ':-D': '😃',
        ';)': '😉',
        ';-)': '😉',
        '(!)': '❗',
        '(?)': '❓',
        '(on)': '💡',
        '(off)': '🚫',
        '(*)': '⭐',
        '(flag)': '🚩',
        '(h)': '👋',
        ':P': '😛',
        ':-P': '😛',
        ':|': '😐',
        ':-|': '😐'
    }
    
    pattern = re.compile(r'(\(y\)|\(n\)|:\)|:-\)|:\(|:-\(|:D|:-D|;\)|;-\)|\(!\)|\(\?\)|\(on\)|\(off\)|\(\*\)|\(flag\)|\(h\)|:P|:-P|:\||:-\|)')
    
    def replace_emoticon(match):
        return emoticon_map.get(match.group(0), match.group(0))
    
    text = re.sub(pattern, replace_emoticon, text)
    
    return text
def format_tables(text):
    def split_text_before_table(text):
        lines = text.split('\n')
        result = []
        for line in lines:
            if CONVERSION_MARKER in line:
                result.append(line)
                continue
            if '|' in line:
                parts = line.split('|', 1)
                if parts[0].strip():
                    result.append(parts[0].strip())
                    result.append('|' + parts[1])
                else:
                    result.append(line)
            else:
                result.append(line)
        return '\n'.join(result)

    def analyze_split_array(split_array, original_string):
        last_type = None
        for i, s in enumerate(split_array):
            if CONVERSION_MARKER in s:
                continue
            s = s.strip()
            current_type = 'header' if '\n' not in s else 'content'

            if last_type == 'content' and current_type == 'content':
                tmp_split = s.split('\n', 1)
                if len(tmp_split) > 1:
                    first_part, second_part = tmp_split
                    index = original_string.find(first_part)
                    last_index = index + len(first_part)

                    new_string = original_string[:last_index] + ' | ' + original_string[last_index:]

                    split_array = new_string.split('|')
                    original_string = new_string
            last_type = current_type

        return split_array, original_string

    def parse_table(table_string):
        cleaned_string = table_string.strip()
        split_array = [s.strip() for s in cleaned_string.split('|')]
        final_split_array, final_string = analyze_split_array(split_array, cleaned_string)

        headers = []
        data = {}
        current_header = None

        for item in final_split_array:
            if CONVERSION_MARKER in item:
                continue
            lines = [line.strip() for line in item.split('\n') if line.strip()]
            if not lines:
                continue

            if '\n' not in item:
                current_header = lines[0]
                headers.append(current_header)
                data[current_header] = []
            else:
                if current_header:
                    data[current_header].extend(lines)

        return headers, data

    def find_and_replace_tables(text):
        lines = text.split('\n')
        tables = []
        table_lines = []
        in_table = False
        table_indices = []
        start_idx = 0
        table_count = 0  # Zähler für die Tabellen

        for i, line in enumerate(lines):
            if CONVERSION_MARKER in line:
                if in_table:
                    headers, data = parse_table('\n'.join(table_lines))
                    tables.append((headers, data))
                    table_indices.append((start_idx, i, table_count))
                    table_lines = []
                    in_table = False
                    table_count += 1
                continue
            if '|' in line:
                if not in_table:
                    if table_lines:
                        headers, data = parse_table('\n'.join(table_lines))
                        tables.append((headers, data))
                        table_lines = []
                if not in_table:
                    start_idx = i
                table_lines.append(line)
                in_table = True
            else:
                if in_table and line.strip():
                    table_lines.append(line)
                else:
                    if in_table:
                        headers, data = parse_table('\n'.join(table_lines))
                        tables.append((headers, data))
                        table_indices.append((start_idx, i, table_count))
                        table_lines = []
                        in_table = False
                        table_count += 1  # Erhöhe den Tabellenzähler

        if table_lines:
            headers, data = parse_table('\n'.join(table_lines))
            tables.append((headers, data))
            table_indices.append((start_idx, len(lines), table_count))

        # Ersetzen der Tabellen im Text durch Markierungen
        for start, end, table_number in reversed(table_indices):
            lines[start:end] = ['\n[TABLE {} START]'.format(table_number + 1)] + lines[start:end] + ['[TABLE {} END]'.format(table_number + 1)]

        return '\n'.join(lines), tables, table_indices

    # Hauptverarbeitungsablauf
    split_text = split_text_before_table(text)
    updated_text, tables, table_indices = find_and_replace_tables(split_text)
    return updated_text, tables, table_indices

def generate_markdown_table(headers, data):
    # Determine the maximum number of rows
    max_rows = max(len(data[header]) for header in data)
    
    # Create table header
    header_line = '| ' + ' | '.join(headers) + ' |'
    separator_line = '| ' + ' | '.join(['---'] * len(headers)) + ' |'
    
    # Create table rows
    rows = []
    for i in range(max_rows):
        row = []
        for header in headers:
            if i < len(data[header]):
                row.append(data[header][i])
            else:
                row.append('')
        rows.append('| ' + ' | '.join(row) + ' |')
    
    # Combine header, separator, and rows
    markdown_table = '\n'.join([header_line, separator_line] + rows)
    return markdown_table

def replace_markers_with_tables(text, tables, table_indices):
    lines = text.split('\n')
    for (start, end, table_number) in table_indices:
        headers, data = tables[table_number]
        if headers and data:
            markdown_table = generate_markdown_table(headers, data)
            start_marker = '[TABLE {} START]'.format(table_number + 1)
            end_marker = '[TABLE {} END]'.format(table_number + 1)
            start_idx = lines.index(start_marker)
            end_idx = lines.index(end_marker)
            lines[start_idx] = markdown_table
            del lines[start_idx + 1:end_idx + 1]  # Entferne alle Zeilen zwischen den Markierungen

    return '\n'.join(lines)

def remove_leading_whitespace(text):
    lines = text.split('\n')
    cleaned_lines = [line.lstrip() for line in lines]
    return '\n'.join(cleaned_lines)

def remove_color(text):
    if text is None:
        return ''

    # Entferne leere Farbtags zuerst
    text = re.sub(r'\{color:[^}]+\}\s*\{color\}', '', text)

    # Dann Farbtags umwandeln
    def replace_color(match):
        color = match.group(1)
        content = match.group(2)
        return f'<span style="color: {color};">{content}</span>'
    text = re.sub(r'\{color:([^}]+)\}([^{]+?)\{color\}', replace_color, text)

    # Entferne alle verbleibenden {color:xxxx} Tags
    text = re.sub(r'\{color:[^}]+\}', '', text)
    # Entferne alle verbleibenden {color} Tags
    text = re.sub(r'\{color\}', '', text)

    return text



def convert_to_markdown(text):
    # Convert code blocks
    text = convert_code_blocks_to_markdown(text)
    # Convert color
    text = convert_color_to_markdown(text)
    # Convert blockquotes
    text = convert_blockquotes_to_markdown(text)
    # Convert images
    text = convert_images_to_markdown(text)
    # Convert noformat blocks
    text = convert_noformat_to_markdown(text)
    # Convert links
    text = convert_links_to_markdown(text)
    
    # Convert special symbols
    text = convert_special_symbols(text)
    
    # Remove leading whitespace before any other formatting
    text = remove_leading_whitespace(text)   

    text = remove_color(text)


 
    # Convert multiline tables first
    result_text, result_tables, table_indices = format_tables(text)
    result_text_with_tables = replace_markers_with_tables(result_text, result_tables, table_indices)

    # Convert headings
    result_text_with_tables = convert_headings_to_markdown(result_text_with_tables)
    
    # Convert unordered lists
    result_text_with_tables = convert_unordered_lists_to_markdown(result_text_with_tables)
    # Convert ordered lists
    result_text_with_tables = convert_ordered_lists_to_markdown(result_text_with_tables)
    # Convert bold text
    result_text_with_tables = convert_bold_text_to_markdown(result_text_with_tables)
    # Convert italic text
    result_text_with_tables = convert_italic_text_to_markdown(result_text_with_tables)
    
    # Entferne die Conversion Marker
    result_text_with_tables = result_text_with_tables.replace(CONVERSION_MARKER, '')

    return result_text_with_tables

# Änderung der Ein- und Ausgabe

print("Lese CSV-Datei ein...")
actions_csv_path = '../matched_actions.csv'
issues_csv_path = '../issues.csv'
actions_df = pd.read_csv(actions_csv_path, sep=';')

print("Entferne CDATA und konvertiere zu String in 'body'...")
actions_df['body'] = actions_df['body'].astype(str).str.replace('<body><![CDATA[', '', regex=False)
actions_df['body'] = actions_df['body'].astype(str).str.replace(']]></body>', '', regex=False)

print("Formatiere Körpertexte...")
actions_df['body'] = actions_df['body'].progress_apply(lambda x: convert_to_markdown(x))

print("Speichere die aktualisierte CSV-Datei...")
actions_df.to_csv(actions_csv_path, index=False, sep=';')

print("Fertig mit der Bearbeitung von Aktionen!")