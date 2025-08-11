import re
from typing import Dict, List
from pyparsing import (
    Combine,
    Group,
    LineEnd,
    LineStart,
    Literal,
    OneOrMore,
    Optional,
    ParserElement,
    ParseResults,
    PrecededBy,
    Regex,
    SkipTo,
    StringEnd,
    StringStart,
    Word,
    ZeroOrMore,
    alphanums,
    printables,
)

CONVERSION_MARKER = '¶'

def read_file(file_path):
    with open(file_path, 'r', encoding='utf-8-sig') as file:
        return file.read()

def write_file(file_path, content):
    with open(file_path, 'w', encoding='utf-8-sig') as file:
        file.write(content)

class MultilineTable:
    def __init__(self):
        pass

    def action(self, tokens: ParseResults) -> str:
        lines = [line for line in tokens if len(line) > 0]
        max_columns_count = max(len(row) for row in lines)
        
        output = [
            "|"
            + "|".join(
                map(
                    lambda cell: cell.replace("\n", "<br>"),
                    row,
                ),
            )
            + "|"
            for row in lines
        ]
        
        output[0] += "|" * (max_columns_count - len(lines[0]))
        output.insert(1, "|" + "-|" * max(max_columns_count, 1))
        return f"{CONVERSION_MARKER}" + f"\n{CONVERSION_MARKER}".join(output) + "\n"

    @property
    def expr(self) -> ParserElement:
        NL = LineEnd().suppress()
        SEP = (Literal("||") | Literal("|")).suppress()
        ROW_BREAK = NL + SEP | NL + NL | StringEnd()
        
        # Simplified IGNORE for this example
        IGNORE = Regex(r'\[.*?\]|\{.*?\}|!.*?!')
        
        ROW = SEP + ZeroOrMore(
            SkipTo(SEP | ROW_BREAK, ignore=IGNORE) + Optional(SEP),
            stop_on=ROW_BREAK | NL + ~SEP,
        )
        EMPTY_LINE = LineStart() + Optional(Regex(r"[ \t]+", flags=re.UNICODE)) + LineEnd()
        return (
            (StringStart() ^ Optional(EMPTY_LINE, default="\n"))
            + OneOrMore(LineStart() + Group(ROW) + NL).set_parse_action(self.action)
            + (StringEnd() | Optional(EMPTY_LINE, default="\n"))
        )

def convert_multiline_tables_to_markdown(text):
    table = MultilineTable()
    return table.expr.transformString(text)

def convert_single_line_table_to_markdown(table):
    rows = table.strip().split('\n')
    markdown_rows = []
    for i, row in enumerate(rows):
        cells = [cell.strip() for cell in row.split('|') if cell.strip()]
        markdown_row = '| ' + ' | '.join(cells) + ' |'
        markdown_rows.append(markdown_row)
    
    if len(markdown_rows) > 1:
        header_cells = len(markdown_rows[0].split('|')) - 2
        markdown_rows.insert(1, '| ' + ' | '.join(['---'] * header_cells) + ' |')
    elif len(markdown_rows) == 1:
        header_cells = len(markdown_rows[0].split('|')) - 2
        markdown_rows.append('| ' + ' | '.join(['---'] * header_cells) + ' |')
    
    return f'{CONVERSION_MARKER}' + f'\n{CONVERSION_MARKER}'.join(markdown_rows)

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
        if not any(url.lower().startswith(prefix) for prefix in ["http", "ftp"]):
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

    # Convert normal links
    text = re.sub(r'\[(.*?)\|(.*?)\]', convert_normal_link, text)
    
    # Convert mailto links
    text = re.sub(r'\[(.*?)\|mailto:(.*?)\]', convert_mailto_link, text)
    
    # Convert attachments
    text = re.sub(r'\[\^(.*?)\]', convert_attachment, text)
    
    # Convert mentions
    text = re.sub(r'\[~(?:accountid:)?(.*?)\]', convert_mention, text)

    return text

def convert_italic_to_markdown(text):
    text = re.sub(r'(^|[^a-zA-Z0-9])_([^_\n]+)_([^a-zA-Z0-9]|$)', lambda m: m.group(1) + '*' + m.group(2) + '*' + m.group(3), text)
    text = re.sub(r'\+\*(.*?)\*\+', r'**_\1_**', text)
    text = re.sub(r'\+(.*?)\+', r'**\1**', text)
    return text

def convert_images_to_markdown(text):
    def replace_image(match):
        return f'{CONVERSION_MARKER}![Image]({match.group(1)})'
    return re.sub(r'!(\S+)!', replace_image, text, flags=re.MULTILINE)

def format_quote(text):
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

def convert_noformat_to_markdown(text):
    def replace_noformat(match):
        content = match.group(1)
        lines = content.split('\n')
        marked_lines = [f'{CONVERSION_MARKER}{line}' for line in lines]
        return f'{CONVERSION_MARKER}```\n{CONVERSION_MARKER}' + f'\n{CONVERSION_MARKER}'.join(marked_lines) + f'\n{CONVERSION_MARKER}```'
    
    return re.sub(r'\{noformat\}(.*?)\{noformat\}', replace_noformat, text, flags=re.DOTALL)

def convert_color_to_markdown(text):
    def replace_color(match):
        color = match.group(1)
        content = match.group(2)
        return f'<span style="color: {color};">{content}</span>'
    return re.sub(r'\{color:([^}]+)\}(.*?)\{color\}', replace_color, text)

def convert_to_markdown(text):
    text = convert_noformat_to_markdown(text)

    # Convert multiline tables first
    text = convert_multiline_tables_to_markdown(text)

    # Then convert single-line tables
    def convert_single_line_tables(match):
        return '\n\n' + convert_single_line_table_to_markdown(match.group(1)) + '\n\n'
    
    text = re.sub(r'(?<!\|)(\|[^|\n]+\|[^\n]*)', convert_single_line_tables, text)

    text = convert_color_to_markdown(text)

    text = re.sub(r'^h1\.?\s*(.*)', f'{CONVERSION_MARKER}# \\1\n', text, flags=re.MULTILINE)
    text = re.sub(r'^h2\.?\s*(.*)', f'{CONVERSION_MARKER}## \\1\n', text, flags=re.MULTILINE)
    text = re.sub(r'^h3\.?\s*(.*)', f'{CONVERSION_MARKER}### \\1\n', text, flags=re.MULTILINE)
    text = re.sub(r'^h4\.?\s*(.*)', f'{CONVERSION_MARKER}#### \\1\n', text, flags=re.MULTILINE)
    text = re.sub(r'^h5\.?\s*(.*)', f'{CONVERSION_MARKER}##### \\1\n', text, flags=re.MULTILINE)

    text = convert_unordered_lists_to_markdown(text)
    text = convert_ordered_lists_to_markdown(text)
    text = convert_links_to_markdown(text)
    
    lines = text.split('\n')
    for i, line in enumerate(lines):
        if not line.startswith(CONVERSION_MARKER):
            line = convert_images_to_markdown(line)
            line = convert_italic_to_markdown(line)
            
            if line != lines[i]:
                lines[i] = CONVERSION_MARKER + line if not line.startswith(CONVERSION_MARKER) else line
    text = '\n'.join(lines)

    text = format_quote(text)

    text = re.sub(r'\n{3,}', '\n\n', text)

    text = text.replace(CONVERSION_MARKER, '')

    return text.strip()

def main():
    input_file = '../vorlage11 - Kopie.txt'
    output_file = '../vorlage1.txt'
    
    content = read_file(input_file)
    converted_content = convert_to_markdown(content)
    write_file(output_file, converted_content)

if __name__ == "__main__":
    main()