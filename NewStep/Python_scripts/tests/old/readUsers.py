import xml.etree.ElementTree as ET
import csv
import os
import re

def find_emails_in_text(text):
    if not text:
        return set()
    # Suche nach E-Mail-Adressen
    email_pattern = r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'
    return set(re.findall(email_pattern, text.lower()))

def find_username_in_text(text):
    if not text:
        return set()
    # Suche nach [~username] Pattern
    username_pattern = r'\[~([^\]]+)\]'
    return set(re.findall(username_pattern, text))

def extract_users_from_xml(xml_path):
    # Parse XML file
    tree = ET.parse(xml_path)
    root = tree.getroot()

    # Dictionary to store user information
    users = {}
    current_id = 1

    # Process each issue
    for issue in root.findall('.//issue'):
        # Sammle Emails und Usernames aus der Beschreibung
        description = issue.find('description')
        if description is not None and description.text:
            description_emails = find_emails_in_text(description.text)
            description_usernames = find_username_in_text(description.text)
            
            # Verknüpfe Emails mit Usernamen aus der Beschreibung
            for username in description_usernames:
                if username not in users:
                    users[username] = {'usernames': set([username]), 'emails': set()}
                users[username]['emails'].update(description_emails)

        # Process assignee
        assignee = issue.find('assignee')
        if assignee is not None and assignee.text:
            full_name = assignee.text
            name_parts = full_name.split()
            
            if full_name not in users:
                users[full_name] = {
                    'id': current_id,
                    'firstname': ' '.join(name_parts[:-1]) if len(name_parts) > 1 else full_name,
                    'name': name_parts[-1] if len(name_parts) > 1 else '',
                    'usernames': set(),
                    'emails': set(),
                    'assigned_tickets': 0,
                    'reporter': False,
                    'comment_author': False
                }
                current_id += 1
            users[full_name]['assigned_tickets'] += 1

        # Process reporter
        reporter = issue.find('reporter')
        if reporter is not None and reporter.text:
            full_name = reporter.text
            name_parts = full_name.split()
            
            if full_name not in users:
                users[full_name] = {
                    'id': current_id,
                    'firstname': ' '.join(name_parts[:-1]) if len(name_parts) > 1 else full_name,
                    'name': name_parts[-1] if len(name_parts) > 1 else '',
                    'usernames': set(),
                    'emails': set(),
                    'assigned_tickets': 0,
                    'reporter': False,
                    'comment_author': False
                }
                current_id += 1
            users[full_name]['reporter'] = True

        # Process comments
        for comment in issue.findall('.//comment'):
            comment_text = comment.find('body')
            author = comment.find('author')
            
            if comment_text is not None and comment_text.text:
                comment_emails = find_emails_in_text(comment_text.text)
                comment_usernames = find_username_in_text(comment_text.text)
                
                # Verknüpfe Emails mit Usernamen aus den Kommentaren
                for username in comment_usernames:
                    if username not in users:
                        users[username] = {'usernames': set([username]), 'emails': set()}
                    users[username]['emails'].update(comment_emails)
            
            if author is not None and author.text:
                full_name = author.text
                name_parts = full_name.split()
                
                if full_name not in users:
                    users[full_name] = {
                        'id': current_id,
                        'firstname': ' '.join(name_parts[:-1]) if len(name_parts) > 1 else full_name,
                        'name': name_parts[-1] if len(name_parts) > 1 else '',
                        'usernames': set(),
                        'emails': set(),
                        'assigned_tickets': 0,
                        'reporter': False,
                        'comment_author': False
                    }
                    current_id += 1
                users[full_name]['comment_author'] = True

    # Prepare final user list
    users_list = []
    for full_name, data in users.items():
        if 'id' in data:  # Only include users with full records
            user_data = {
                'ID': data['id'],
                'Firstname': data['firstname'],
                'Name': data['name'],
                'Username': ','.join(data['usernames']) if data['usernames'] else '',
                'Email': ','.join(data['emails']) if data['emails'] else '',
                'Assigned Tickets': data['assigned_tickets'],
                'Reporter': 'yes' if data['reporter'] else 'no',
                'Comment Author': 'yes' if data['comment_author'] else 'no'
            }
            users_list.append(user_data)

    # Sort by lastname, firstname
    users_list.sort(key=lambda x: (x['Name'], x['Firstname']))
    return users_list

def save_to_csv(users_data, output_path):
    # Ensure directory exists
    os.makedirs(os.path.dirname(output_path), exist_ok=True)

    # Define CSV headers
    headers = ['ID', 'Firstname', 'Name', 'Username', 'Email', 'Assigned Tickets', 'Reporter', 'Comment Author']

    # Write to CSV
    with open(output_path, 'w', newline='', encoding='utf-8') as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=headers, delimiter=';')
        writer.writeheader()
        writer.writerows(users_data)

def main():
    # Define paths
    xml_path = 'D:/ULTRASAT.xml'
    output_path = r'C:\Users\Heribert\Redmine_Desy\NewStep\users.csv'

    try:
        # Extract users from XML
        users_data = extract_users_from_xml(xml_path)
        
        # Save to CSV
        save_to_csv(users_data, output_path)
        
        print(f"Successfully created CSV file at: {output_path}")
        print(f"Found {len(users_data)} users")
        
        # Print found data for verification
        for user in users_data:
            print(f"\nUser: {user['Firstname']} {user['Name']}")
            print(f"Username: {user['Username']}")
            print(f"Email: {user['Email']}")
        
    except Exception as e:
        print(f"An error occurred: {str(e)}")

if __name__ == "__main__":
    main()