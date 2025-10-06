# Image Rename Tool

A Python GUI application built with Tkinter that helps you rename image files based on names from an Excel file using fuzzy string matching.

## Features

- **Folder Selection**: Browse and select a folder containing image files
- **Image Detection**: Automatically detects common image formats (JPG, PNG, GIF, BMP, TIFF, WEBP)
- **Excel Integration**: Load names from Excel files (.xlsx, .xls)
- **Fuzzy Matching**: Uses intelligent string matching to find similar names even when they're not exactly the same
- **Adjustable Similarity**: Set minimum match confidence (50-100%)
- **Preview Function**: See what files will be renamed before executing
- **Safe Renaming**: Confirmation dialogs and error handling to prevent data loss
- **Tabbed Interface**: Organized view of image files, Excel names, and matches

## Installation

1. Make sure you have Python 3.7+ installed
2. Install required packages:
```bash
pip install pandas openpyxl pillow fuzzywuzzy python-levenshtein xlrd
```

## Usage

1. **Run the application**:
```bash
python main.py
```

2. **Select Image Folder**: Click "Browse Folder" to select the folder containing your images

3. **Select Excel File**: Click "Browse Excel File" to select your Excel file containing the new names
   - **Supported formats**: .xlsx, .xls, .xlsm (Excel Macro-Enabled)
   - **Multi-sheet support**: If your Excel file has multiple sheets, you'll be prompted to select which sheet to use
   - The application will read names from the **second column (column B)** starting from **row 15**
   - Make sure your selected sheet has names in column B (second column) from row 15 onwards
   - Rows 1-14 will be ignored (can contain headers, metadata, or other information)
   - Empty cells in the name column will be skipped automatically

4. **Find Matches**: Click "Find Matches" to run the matching algorithm
   - Adjust the "Minimum Match Score" slider to control how similar names need to be
   - Higher scores = more strict matching
   - Lower scores = more flexible matching

5. **Review Results**: Check the "Matches" tab to see proposed renames with confidence scores

6. **Preview**: Click "Preview Rename" to see exactly what will be renamed

7. **Execute**: Click "Execute Rename" to perform the actual renaming
   - A confirmation dialog will appear
   - The operation cannot be undone, so make sure you have backups!

## How the Matching Works

The application uses fuzzy string matching to compare image filenames (without extensions) with names from your Excel file. It:

1. Removes file extensions from image names
2. Compares each image name with all Excel names
3. Finds the best match for each image
4. Only shows matches above your specified confidence threshold
5. Uses algorithms that handle typos, different spacing, and minor variations

## Example

If you have:
- Image files: `john_doe_photo.jpg`, `jane-smith-pic.png`
- Excel file with names in column B starting from row 15: `B15: John Doe`, `B16: Jane Smith`

The application will match:
- `john_doe_photo.jpg` → `John Doe.jpg` (using column B, row 15)
- `jane-smith-pic.png` → `Jane Smith.png` (using column B, row 16)

## Tips

- **Backup your files** before running the rename operation
- **Start with a high match score** (80-90%) to ensure accurate matches
- **Use the preview function** to verify matches before executing
- **Check for duplicate names** in your Excel file to avoid conflicts
- **Ensure Excel names are valid filenames** (no special characters like /, \\, :, etc.)

## File Structure

```
image-rename/
├── main.py                          # Main application entry point
├── README.md                        # This file
├── create_sample_excel.py          # Utility to create sample Excel files
├── methods/                         # Modular code organization
│   ├── __init__.py                 # Package initialization
│   ├── file_operations.py          # File system operations (folder/Excel selection)
│   ├── matching.py                 # Fuzzy string matching algorithms
│   ├── ui_helpers.py               # UI update and display helpers
│   └── rename_operations.py        # File renaming and preview operations
└── .venv/                          # Virtual environment (created automatically)
```

## Code Organization

The application is now organized into logical modules:

- **`main.py`**: Contains the main `ImageRenameApp` class with UI setup and coordination
- **`methods/file_operations.py`**: Handles all file system operations including:
  - Image folder selection and scanning
  - Excel file loading and parsing
  - Supported file format detection
- **`methods/matching.py`**: Contains fuzzy matching algorithms:
  - Primary matching logic using fuzzywuzzy
  - Custom matching functions with different scoring methods
  - Support for multiple match candidates
- **`methods/ui_helpers.py`**: UI management functions:
  - Display updates for lists and trees
  - Score label updates
  - Data clearing and refresh operations
- **`methods/rename_operations.py`**: File renaming functionality:
  - Preview generation
  - Safe rename execution with error handling
  - Validation and safety checks

## Troubleshooting

**Q: The application doesn't find any matches**
A: Try lowering the minimum match score or check that your Excel file has names in **column B (second column) starting from row 15**

**Q: I get permission errors when renaming**
A: Make sure the files aren't open in other applications and you have write permissions to the folder

**Q: Some characters in Excel names cause errors**
A: Excel names should not contain characters that are invalid in filenames (< > : " | ? * \\ /)

**Q: The Excel file won't load**
A: Make sure it's a valid .xlsx, .xls, or .xlsm file and not corrupted. For macro-enabled files (.xlsm), the application will automatically use the appropriate engine.

## License

This project is open source and available under the MIT License.