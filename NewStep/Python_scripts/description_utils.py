import re

CONVERSION_MARKER = '¶'

def convert_bold_text_to_markdown(text):
    bold_patterns = [
        (r'^\t*\*\*(.*?)\*\*', '**'),  # **Bold Text** at start of line
        (r'^\t*__(.*?)__', '__'),      # __Bold Text__ at start of line
        (r'^\t*\+(.*?)\+', '**')       # +Bold Text+ at start of line
    ]
    for pattern, marker in bold_patterns:
        text = re.sub(pattern, lambda match: f"{marker}{match.group(1)}{marker}", text, flags=re.MULTILINE)
    return text

def convert_italic_text_to_markdown(text):
    text = re.sub(r'(^|\t*)_([^_\n]+)_([^a-zA-Z0-9]|$)', lambda m: m.group(1) + '*' + m.group(2) + '*' + m.group(3), text)
    text = re.sub(r'\+\*(.*?)\*\+', r'**_\1_**', text)
    text = re.sub(r'\+(.*?)\+', r'**\1**', text)
    return text

def convert_images_to_markdown(text):
    image_pattern = re.compile(r'!\s*([^|!]+?\.\w+)\s*(?:\|[^!]*?)?!', re.MULTILINE)
    return re.sub(image_pattern, lambda match: f'{CONVERSION_MARKER}![Image]({match.group(1).strip()})\n\n', text)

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
    return re.sub(code_block_pattern, lambda match: f"```\n{match.group(1).strip()}\n```", text)

def convert_unordered_lists_to_markdown(text):
    def replace_list(match):
        stars = match.group(1)
        content = match.group(2)
        indent = "    " * (len(stars) - 1) if len(stars) > 1 else ""
        return f'{CONVERSION_MARKER}{indent}- {content}'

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
        return f"{CONVERSION_MARKER}<{email}>" if (alias == email) or not alias.strip() else f"{CONVERSION_MARKER}[{alias}](mailto:{email})"

    def convert_attachment(match):
        return f"{CONVERSION_MARKER}[{match.group(1)}]({match.group(1)})"

    def convert_mention(match):
        return f"{CONVERSION_MARKER}@{match.group(1)}"

    text = re.sub(r'\[(.*?)\|(https?://.*?)\]', convert_normal_link, text)
    text = re.sub(r'\[(https?://.*?)\]', lambda m: f"{CONVERSION_MARKER}<{m.group(1)}>", text)
    text = re.sub(r'\[(.*?)\|mailto:(.*?)\]', convert_mailto_link, text)
    text = re.sub(r'\[\^(.*?)\]', convert_attachment, text)
    text = re.sub(r'\[~(?:accountid:)?(.*?)\]', convert_mention, text)

    return text

def convert_headings_to_markdown(text):
    for i in range(1, 6):
        pattern = rf'^h{i}\.\s*(.*?)$'
        replacement = f'\n{CONVERSION_MARKER}' + '#' * i + r' \1\n'
        text = re.sub(pattern, replacement, text, flags=re.MULTILINE)
    return text

def convert_special_symbols(text):
    replacements = {
        '(/)': '✔️',
        '(?)': '❓',
        '(x)': '❌',
        '&apos;': "'",
        '&lt;': '<',
        '&gt;': '>',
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
    
    for old, new in replacements.items():
        text = text.replace(old, new)
    return text

def remove_color(text):
    if text is None:
        return ''
    text = re.sub(r'\{color:[^}]+\}\s*\{color\}', '', text)
    text = re.sub(r'\{color:([^}]+)\}([^{]+?)\{color\}', r'\2', text)
    text = re.sub(r'\{color:[^}]+\}', '', text)
    text = re.sub(r'\{color\}', '', text)
    return text

def generate_markdown_table(headers, data):
    max_rows = max(len(data[header]) for header in data)
    header_line = '| ' + ' | '.join(headers) + ' |'
    separator_line = '| ' + ' | '.join(['---'] * len(headers)) + ' |'
    
    rows = []
    for i in range(max_rows):
        row = []
        for header in headers:
            row.append(data[header][i] if i < len(data[header]) else '')
        rows.append('| ' + ' | '.join(row) + ' |')
    
    return '\n'.join([header_line, separator_line] + rows)

def format_tables(text):
    """
    Format tables in the text and return the formatted text along with table data
    
    Args:
        text (str): Input text containing tables
        
    Returns:
        tuple: (formatted_text, tables_data, table_indices)
    """
    def clean_cell(cell):
        """Clean individual cell content"""
        return cell.strip().replace('\n', ' ').replace('\r', '')
    
    def parse_table_rows(text):
        """Parse table text into rows"""
        # Split into rows and remove empty lines
        rows = [row.strip() for row in text.split('\n') if row.strip()]
        parsed_rows = []
        
        for row in rows:
            # Handle both || and | delimiters
            if '||' in row:  # Header row
                cells = [clean_cell(cell) for cell in row.split('||') if cell.strip()]
            else:  # Data row
                cells = [clean_cell(cell) for cell in row.split('|') if cell.strip()]
            
            if cells:  # Only add non-empty rows
                parsed_rows.append(cells)
        
        return parsed_rows
    
    def parse_table_data(rows):
        """Convert rows into headers and data structure"""
        if not rows:
            return [], {}
            
        headers = rows[0]
        data = {header: [] for header in headers}
        
        for row in rows[1:]:
            for i, cell in enumerate(row):
                if i < len(headers):
                    data[headers[i]].append(cell)
        
        return headers, data

    # Find and process tables
    lines = text.split('\n')
    tables = []
    table_indices = []
    current_table = []
    in_table = False
    start_idx = 0
    table_count = 0
    
    for i, line in enumerate(lines):
        if '||' in line or '|' in line:
            if not in_table:
                start_idx = i
                in_table = True
            current_table.append(line)
        elif in_table:
            if current_table:
                rows = parse_table_rows('\n'.join(current_table))
                headers, data = parse_table_data(rows)
                if headers and data:
                    tables.append((headers, data))
                    table_indices.append((start_idx, i, table_count))
                    table_count += 1
            current_table = []
            in_table = False
    
    # Handle last table if exists
    if current_table:
        rows = parse_table_rows('\n'.join(current_table))
        headers, data = parse_table_data(rows)
        if headers and data:
            tables.append((headers, data))
            table_indices.append((start_idx, len(lines), table_count))
    
    # Mark table positions in text with empty lines before and after
    for start, end, table_num in reversed(table_indices):
        lines[start:end] = ['', f'[TABLE {table_num + 1} START]', f'[TABLE {table_num + 1} END]', '']
    
    return '\n'.join(lines), tables, table_indices


def format_description(text):
    if not text:
        return '', []

    text = str(text).strip()
    
    try:
        text = convert_code_blocks_to_markdown(text)
        text = remove_color(text)
        text = convert_images_to_markdown(text)
        text = convert_links_to_markdown(text)
        text = convert_special_symbols(text)
        
        result_text, result_tables, table_indices = format_tables(text)
        
        text = convert_headings_to_markdown(result_text)
        text = convert_unordered_lists_to_markdown(text)
        text = convert_ordered_lists_to_markdown(text)
        text = convert_bold_text_to_markdown(text)
        text = convert_italic_text_to_markdown(text)
        text = convert_blockquotes_to_markdown(text)
        
        text = text.replace(CONVERSION_MARKER, '')
        
        if table_indices:
            for start, end, table_number in reversed(table_indices):
                headers, data = result_tables[table_number]
                if headers and data:
                    markdown_table = generate_markdown_table(headers, data)
                    start_marker = f'[TABLE {table_number + 1} START]'
                    end_marker = f'[TABLE {table_number + 1} END]'
                    text = text.replace(
                        text[text.find(start_marker):text.find(end_marker) + len(end_marker)],
                        markdown_table
                    )
        
        return text, result_tables
        
    except Exception as e:
        print(f"Error in format_description: {e}")
        return '', []