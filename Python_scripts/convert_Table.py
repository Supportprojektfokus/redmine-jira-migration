import os
import sys

def convert_table_to_markdown(text):
    lines = text.strip().split('\n')
    markdown_lines = []
    table_content = []
    in_table = False

    for line in lines:
        if '|' in line and not in_table:
            # Beginn der Tabelle gefunden
            in_table = True
            parts = line.split('|', 1)
            if parts[0].strip().startswith('h1.'):
                markdown_lines.append(f"# {parts[0].strip()[3:].strip()}")
                line = '|' + parts[1]
            table_content = line.split('|')
            table_content = [cell.strip() for cell in table_content if cell.strip()]
        elif in_table and '|' in line:
            # Weitere Tabellenzeilen
            cells = line.split('|')
            for i, cell in enumerate(cells):
                if i < len(table_content):
                    table_content[i] += f"\n{cell.strip()}"
                else:
                    table_content.append(cell.strip())
        elif in_table:
            # Ende der Tabelle erreicht
            processed_table = process_table(table_content)
            if processed_table:
                markdown_lines.extend(processed_table)
            table_content = []
            in_table = False
            markdown_lines.append(line)
        else:
            markdown_lines.append(line)

    if table_content:
        # Verarbeite die letzte Tabelle, falls vorhanden
        processed_table = process_table(table_content)
        if processed_table:
            markdown_lines.extend(processed_table)

    return '\n'.join(markdown_lines)

def process_table(table_content):
    if not table_content:
        print("Warning: Empty table content", file=sys.stderr)
        return []

    num_columns = len(table_content)
    if num_columns == 0:
        print(f"Warning: No columns found in table", file=sys.stderr)
        return []

    markdown_table = []
    markdown_table.append('| ' + ' | '.join(table_content) + ' |')
    markdown_table.append('|' + '|'.join(['---' for _ in range(num_columns)]) + '|')

    return markdown_table

def read_file(file_path):
    try:
        with open(file_path, 'r', encoding='utf-8-sig') as file:
            return file.read()
    except IOError as e:
        print(f"Error reading file {file_path}: {e}", file=sys.stderr)
        return None

def write_file(file_path, content):
    try:
        with open(file_path, 'w', encoding='utf-8-sig') as file:
            file.write(content)
    except IOError as e:
        print(f"Error writing to file {file_path}: {e}", file=sys.stderr)

def main():
    script_dir = os.path.dirname(os.path.abspath(__file__))
    input_file = os.path.join(script_dir, '..', 'convert_table.txt')
    output_file = os.path.join(script_dir, '..', 'vorlage1.txt')
    
    content = read_file(input_file)
    if content is None:
        return

    converted_content = convert_table_to_markdown(content)
    write_file(output_file, converted_content)
    print(f"Conversion complete. Output saved to {output_file}")

if __name__ == "__main__":
    main()