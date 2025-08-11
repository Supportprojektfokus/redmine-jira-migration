import pandas as pd

def extract_user_info_from_text(xml_content):
    users = []
    lines = xml_content.strip().split('\n')
    for line in lines:
        if line.strip().startswith('<User'):
            attributes = {}
            content = line.strip()[6:-2].strip()
            attr_pairs = content.split('" ')
            for pair in attr_pairs:
                if '="' in pair:
                    key, value = pair.split('="')
                    attributes[key] = value
            users.append(attributes)
    return users

def main(issues_csv_path, user_xml_path, output_csv_path):
    # Lese issues.csv
    issues_df = pd.read_csv(issues_csv_path, sep=';')

    # Lese User.xml
    with open(user_xml_path, 'r', encoding='utf-8') as file:
        xml_content = file.read()
    users_info = extract_user_info_from_text(xml_content)
    users_df = pd.DataFrame(users_info)

    # Vergleiche und speichere die abgeglichenen Benutzer
    unique_names = pd.unique(issues_df[['reporter', 'assignee', 'creator']].values.ravel('K'))
    matched_users = users_df[users_df['userName'].isin(unique_names) | users_df['lowerUserName'].isin(unique_names)]
    matched_users.to_csv(output_csv_path, sep=';', index=False)

if __name__ == "__main__":
    issues_csv_path = '../issues.csv'
    user_xml_path = '../Diverses/entities.xml'
    output_csv_path = '../matched_users_semicolon.csv'
    main(issues_csv_path, user_xml_path, output_csv_path)
