# Import required library
import pandas as pd

# File path for the input (XML as text) and output (CSV) files
file_path = 'C:/Users/Heribert/Redmine_Desy/Diverses/entities.xml'  # Adjust this to your actual file path
csv_file_path = 'C:/Users/Heribert/Redmine_Desy/matched_status.csv'  # Adjust the output path

# Initialize an empty list to hold the extracted data
data = []

try:
    # Open the file and read line by line
    with open(file_path, 'r', encoding='utf-8') as file:
        for line in file:
            # Check if the line starts with '<Status' and ends with '/>', indicating a valid element
            if line.strip().startswith('<Status') and line.strip().endswith('/>'):
                # Use a simple parsing approach to extract attribute values
                id_value = sequence = name = iconurl = statuscategory = description = ''
                if 'id="' in line:
                    id_value = line.split('id="')[1].split('"')[0]
                if 'sequence="' in line:
                    sequence = line.split('sequence="')[1].split('"')[0]
                if 'name="' in line:
                    name = line.split('name="')[1].split('"')[0]
                if 'iconurl="' in line:
                    iconurl = line.split('iconurl="')[1].split('"')[0]
                if 'statuscategory="' in line:
                    statuscategory = line.split('statuscategory="')[1].split('"')[0]
                if 'description="' in line:
                    description = line.split('description="')[1].split('"')[0]
                
                # Append the extracted data to the list
                if id_value:  # Ensure there's an 'id' attribute
                    data.append({
                        'id': id_value,
                        'sequence': sequence,
                        'name': name,
                        'description': description,
                        'iconurl': iconurl,
                        'statuscategory': statuscategory
                    })
except Exception as e:
    # Handle any errors during file processing
    print(f"An error occurred: {e}")

# Check if data extraction was successful
if data:
    # Convert the list of dictionaries to a DataFrame
    df = pd.DataFrame(data)
    
    # Save the DataFrame to a CSV file
    df.to_csv(csv_file_path, index=False)
    
    print(f"Data successfully extracted to {csv_file_path}")
else:
    print("No data extracted or an error occurred.")
