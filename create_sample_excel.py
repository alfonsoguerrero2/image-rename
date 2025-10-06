import pandas as pd

# Create a sample Excel file with names starting from row 15, column B
# First, create empty rows 1-14 with some sample header/metadata

# Create the full data structure
all_data = []

# Add 14 rows of header/metadata (rows 1-14)
header_data = [
    ['Report Title:', 'Image Name Mapping'],
    ['Generated:', '2025-10-06'],
    ['Department:', 'Photography'],
    ['Project:', 'Image Renaming'],
    ['', ''],
    ['Instructions:', 'Names are listed below'],
    ['Starting Row:', '15'],
    ['Column:', 'B (Second Column)'],
    ['', ''],
    ['', ''],
    ['', ''],
    ['', ''],
    ['ID', 'Name'],  # Header row
    ['--', '----']   # Separator row
]

# Add the actual names starting from row 15 (index 14)
name_data = [
    ("ID001", "John Doe"),
    ("ID002", "Jane Smith"), 
    ("ID003", "Robert Johnson"),
    ("ID004", "Emily Davis"),
    ("ID005", "Michael Brown"),
    ("ID006", "Sarah Wilson"),
    ("ID007", "David Miller"),
    ("ID008", "Lisa Anderson"),
    ("ID009", "James Taylor"),
    ("ID010", "Jennifer Garcia")
]

# Combine header data and name data
all_data = header_data + list(name_data)

# Create DataFrame
df = pd.DataFrame(all_data, columns=['Column_A', 'Column_B'])

# Save to Excel file
df.to_excel('sample_names.xlsx', index=False, header=False)
print("Sample Excel file 'sample_names.xlsx' created successfully!")
print("\nFile structure:")
print("Rows 1-14: Headers and metadata")
print("Row 15 onwards: Names in Column B")
print("\nNames starting from row 15, column B:")
for i, (id_val, name) in enumerate(name_data, 15):
    print(f"Row {i:2d}: {id_val:8} | {name}")
print(f"\nNote: The application will read names from column B starting at row 15.")