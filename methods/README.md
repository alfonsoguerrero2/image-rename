# Methods Module Overview

This folder contains the modular components of the Image Rename Tool, organized by functionality.

## Module Descriptions

### `file_operations.py`
**Purpose**: File system operations and data loading
**Key Functions**:
- `select_image_folder()` - Open folder dialog and load images
- `load_image_files()` - Scan folder for supported image formats
- `select_excel_file()` - Open Excel file dialog (supports .xlsx, .xls, .xlsm) with sheet selection
- `select_excel_sheet()` - Present sheet selection dialog for multi-sheet Excel files
- `load_excel_names()` - Parse selected Excel sheet and extract names from column B starting at row 15
- `get_image_extensions()` - Returns supported image file extensions

### `matching.py`
**Purpose**: String matching algorithms for pairing images with Excel names
**Key Functions**:
- `find_matches()` - Main matching function using fuzzy logic
- `get_custom_match()` - Custom matching with specific parameters
- `get_all_matches()` - Get multiple potential matches for review

**Matching Algorithm**: Uses fuzzywuzzy library with ratio scoring to handle:
- Typos and spelling variations
- Different spacing and punctuation
- Partial name matches
- Case insensitive comparisons

### `ui_helpers.py`
**Purpose**: User interface updates and display management
**Key Functions**:
- `update_score_label()` - Update minimum score display
- `update_matches_display()` - Refresh the matches tree view
- `clear_all()` - Reset all application data
- `refresh_image_list()` / `refresh_excel_list()` - Refresh display lists
- `get_selected_image()` / `get_selected_excel_name()` - Get user selections

### `rename_operations.py`
**Purpose**: File renaming operations with safety checks
**Key Functions**:
- `preview_rename()` - Show preview dialog of planned renames
- `execute_rename()` - Perform actual file renaming with error handling
- `validate_rename_safety()` - Check for potential conflicts
- `generate_rename_report()` - Create detailed rename report

**Safety Features**:
- Duplicate target name detection
- Existing file conflict checking
- Comprehensive error reporting
- Automatic rollback on failures

## Import Usage

Each module is designed as a collection of static methods that take the main app instance as a parameter:

```python
from methods.file_operations import FileOperations
from methods.matching import MatchingOperations
from methods.ui_helpers import UIHelpers  
from methods.rename_operations import RenameOperations

# Usage examples:
FileOperations.select_image_folder(app_instance)
MatchingOperations.find_matches(app_instance)
UIHelpers.update_matches_display(app_instance)
RenameOperations.preview_rename(app_instance)
```

This modular design makes the code more maintainable, testable, and allows for easy extension of functionality.