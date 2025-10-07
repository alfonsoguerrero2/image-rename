"""
File Operations Module
Handles all file system operations including folder selection, 
file loading, and Excel file processing.
"""

import tkinter as tk
from tkinter import filedialog, messagebox, simpledialog
import pandas as pd
from pathlib import Path


class FileOperations:
    """Class containing all file operation methods"""
    
    @staticmethod
    def get_image_extensions():
        """Return supported image file extensions"""
        return {'.jpg', '.jpeg', '.png', '.gif', '.bmp', '.tiff', '.webp'}
    
    @staticmethod
    def select_image_folder(app_instance):
        """Open dialog to select image folder"""
        folder_path = filedialog.askdirectory(title="Select Image Folder")
        if folder_path:
            app_instance.image_folder_path.set(folder_path)
            FileOperations.load_image_files(app_instance)
    
    @staticmethod
    def select_output_folder(app_instance):
        """Open dialog to select output folder for processed images"""
        folder_path = filedialog.askdirectory(title="Select Output Folder")
        if folder_path:
            app_instance.output_folder_path.set(folder_path)
    
    @staticmethod
    def load_image_files(app_instance):
        """Load and display image files from selected folder"""
        if not app_instance.image_folder_path.get():
            return
        
        # Supported image extensions
        image_extensions = FileOperations.get_image_extensions()
        
        app_instance.image_files = []
        folder_path = Path(app_instance.image_folder_path.get())
        
        try:
            for file_path in folder_path.iterdir():
                if file_path.is_file() and file_path.suffix.lower() in image_extensions:
                    app_instance.image_files.append(file_path.name)
            
            # Update listbox
            app_instance.images_listbox.delete(0, tk.END)
            for image_file in sorted(app_instance.image_files):
                app_instance.images_listbox.insert(tk.END, image_file)
            
            messagebox.showinfo("Success", f"Found {len(app_instance.image_files)} image files")
            
        except Exception as e:
            messagebox.showerror("Error", f"Error loading image files: {str(e)}")
    
    @staticmethod
    def select_excel_file(app_instance):
        """Open dialog to select Excel file and sheet"""
        file_path = filedialog.askopenfilename(
            title="Select Excel File",
            filetypes=[
                ("Excel files", "*.xlsx *.xls *.xlsm"), 
                ("Excel Macro-Enabled", "*.xlsm"),
                ("Excel Workbook", "*.xlsx"),
                ("Excel 97-2003", "*.xls"),
                ("All files", "*.*")
            ]
        )
        if file_path:
            app_instance.excel_file_path.set(file_path)
            # First, let user select the sheet
            if FileOperations.select_excel_sheet(app_instance, file_path):
                FileOperations.load_excel_names(app_instance)
    
    @staticmethod
    def select_excel_sheet(app_instance, file_path):
        """Let user select which Excel sheet to use"""
        try:
            # Read Excel file to get sheet names
            if file_path.lower().endswith('.xlsm'):
                excel_file = pd.ExcelFile(file_path, engine='openpyxl')
            elif file_path.lower().endswith('.xls'):
                excel_file = pd.ExcelFile(file_path, engine='xlrd')
            else:
                excel_file = pd.ExcelFile(file_path, engine='openpyxl')
            
            sheet_names = excel_file.sheet_names
            print(f"Available sheets: {sheet_names}")
            
            if len(sheet_names) == 1:
                # Only one sheet, use it automatically
                app_instance.selected_sheet = sheet_names[0]
                messagebox.showinfo("Sheet Selected", f"Using sheet: '{sheet_names[0]}'")
                return True
            
            # Multiple sheets, let user choose
            sheet_selection_window = tk.Toplevel(app_instance.root)
            sheet_selection_window.title("Select Excel Sheet")
            sheet_selection_window.geometry("400x300")
            sheet_selection_window.transient(app_instance.root)
            sheet_selection_window.grab_set()
            
            # Center the window
            sheet_selection_window.update_idletasks()
            x = (sheet_selection_window.winfo_screenwidth() // 2) - (400 // 2)
            y = (sheet_selection_window.winfo_screenheight() // 2) - (300 // 2)
            sheet_selection_window.geometry(f"+{x}+{y}")
            
            tk.Label(sheet_selection_window, text="Select which sheet to use for image names:", 
                    font=("Arial", 12)).pack(pady=10)
            
            tk.Label(sheet_selection_window, text="Names will be read from Column B and new names from Column C, starting at Row 15", 
                    font=("Arial", 10), fg="gray").pack(pady=5)
            
            # Create listbox for sheet selection
            listbox_frame = tk.Frame(sheet_selection_window)
            listbox_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
            
            sheet_listbox = tk.Listbox(listbox_frame, font=("Arial", 11))
            scrollbar = tk.Scrollbar(listbox_frame, orient="vertical", command=sheet_listbox.yview)
            sheet_listbox.configure(yscrollcommand=scrollbar.set)
            
            for sheet in sheet_names:
                sheet_listbox.insert(tk.END, sheet)
            
            sheet_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
            scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
            
            # Select first sheet by default
            sheet_listbox.selection_set(0)
            
            # Result variable
            selected_sheet = [None]
            
            def on_select():
                selection = sheet_listbox.curselection()
                if selection:
                    selected_sheet[0] = sheet_names[selection[0]]
                    sheet_selection_window.destroy()
                else:
                    messagebox.showwarning("No Selection", "Please select a sheet")
            
            def on_cancel():
                sheet_selection_window.destroy()
            
            # Buttons
            button_frame = tk.Frame(sheet_selection_window)
            button_frame.pack(pady=10)
            
            tk.Button(button_frame, text="Select", command=on_select, 
                     bg="#4CAF50", fg="white", font=("Arial", 10)).pack(side=tk.LEFT, padx=10)
            tk.Button(button_frame, text="Cancel", command=on_cancel, 
                     font=("Arial", 10)).pack(side=tk.LEFT, padx=10)
            
            # Wait for window to close
            app_instance.root.wait_window(sheet_selection_window)
            
            if selected_sheet[0]:
                app_instance.selected_sheet = selected_sheet[0]
                messagebox.showinfo("Sheet Selected", f"Selected sheet: '{selected_sheet[0]}'")
                return True
            else:
                return False
                
        except Exception as e:
            messagebox.showerror("Error", f"Error reading Excel file sheets: {str(e)}")
            return False
    
    @staticmethod
    def load_excel_names(app_instance):
        """Load names from Excel file starting from row 15, column 2 (original names) and column 3 (new names)"""
        if not app_instance.excel_file_path.get():
            return
        
        if not hasattr(app_instance, 'selected_sheet') or not app_instance.selected_sheet:
            messagebox.showerror("Error", "No Excel sheet selected")
            return
        
        try:
            file_path = app_instance.excel_file_path.get()
            selected_sheet = app_instance.selected_sheet
            print(f"Loading Excel file: {file_path}")
            print(f"Selected sheet: {selected_sheet}")
            
            # First, let's read the entire sheet to see what we're working with
            print("Reading entire sheet to inspect structure...")
            
            if file_path.lower().endswith('.xlsm'):
                # For macro-enabled files, use openpyxl engine
                df_full = pd.read_excel(file_path, sheet_name=selected_sheet, header=None, engine='openpyxl')
                print("Using openpyxl engine for .xlsm file")
            elif file_path.lower().endswith('.xls'):
                # For older Excel files, use xlrd engine
                df_full = pd.read_excel(file_path, sheet_name=selected_sheet, header=None, engine='xlrd')
                print("Using xlrd engine for .xls file")
            else:
                # For .xlsx files, use openpyxl (default)
                df_full = pd.read_excel(file_path, sheet_name=selected_sheet, header=None, engine='openpyxl')
                print("Using openpyxl engine for .xlsx file")
            
            print(f"Full sheet '{selected_sheet}' shape: {df_full.shape}")
            print(f"Full sheet columns: {df_full.columns.tolist()}")
            print(f"First 5 rows of full sheet:\n{df_full.head()}")
            
            # Check if the full sheet has data
            if df_full.empty or len(df_full.columns) == 0:
                messagebox.showerror("Error", f"Sheet '{selected_sheet}' appears to be empty or has no data.")
                return
            
            # Now try to read from row 15 onwards
            if len(df_full) > 14:  # Make sure we have at least 15 rows
                print(f"Reading from row 15 onwards (sheet has {len(df_full)} total rows)")
                df = df_full.iloc[14:].reset_index(drop=True)  # Skip first 14 rows
            else:
                print(f"Sheet only has {len(df_full)} rows, using all data")
                df = df_full
                messagebox.showwarning("Warning", f"Sheet '{selected_sheet}' only has {len(df_full)} rows. Expected data to start from row 15.")
            
            print(f"Data from row 15 onwards shape: {df.shape}")
            print(f"First few rows from row 15:\n{df.head()}")
            
            # Check if Excel file has at least 3 columns for both original and new names
            if len(df.columns) < 3:
                messagebox.showwarning("Warning", f"Excel file has only {len(df.columns)} columns. Column C (new names) not found. Will only load original names from column B.")
                has_new_names = False
            else:
                has_new_names = True
            
            # Check if we have data in the second column
            if 1 >= len(df.columns):
                messagebox.showerror("Error", "No second column found in the data starting from row 15.")
                return
            
            # Use second column (index 1) for original names, skip any NaN values
            second_column = df.iloc[:, 1].dropna()
            print(f"Second column data: {second_column.head(10).tolist()}")
            
            # Convert to string and filter out any empty strings
            app_instance.excel_names = [str(name).strip() for name in second_column if str(name).strip() and str(name).strip().lower() != 'nan']
            
            # Load new names from third column if available
            if has_new_names:
                third_column = df.iloc[:, 2].dropna()
                print(f"Third column data: {third_column.head(10).tolist()}")
                app_instance.excel_new_names = [str(name).strip() for name in third_column if str(name).strip() and str(name).strip().lower() != 'nan']
                
                # Ensure both lists have the same length by padding with None if needed
                max_length = max(len(app_instance.excel_names), len(app_instance.excel_new_names))
                app_instance.excel_names.extend([None] * (max_length - len(app_instance.excel_names)))
                app_instance.excel_new_names.extend([None] * (max_length - len(app_instance.excel_new_names)))
            else:
                # If no third column, set new names to None
                app_instance.excel_new_names = [None] * len(app_instance.excel_names)
            
            print(f"Extracted original names: {app_instance.excel_names[:10]}...")  # Show first 10 names
            if has_new_names:
                print(f"Extracted new names: {app_instance.excel_new_names[:10]}...")  # Show first 10 new names
            
            # If we got no valid names, show error
            if not app_instance.excel_names:
                messagebox.showerror("Error", f"No valid names found in the second column starting from row 15 of the Excel file.\nSecond column contains: {second_column.tolist()[:10]}")
                return
            
            # Update listbox - show both original and new names if available
            app_instance.excel_listbox.delete(0, tk.END)
            for i, name in enumerate(app_instance.excel_names):
                if name:  # Only show non-None names
                    if has_new_names and i < len(app_instance.excel_new_names) and app_instance.excel_new_names[i]:
                        display_text = f"{name} → {app_instance.excel_new_names[i]}"
                    else:
                        display_text = name
                    app_instance.excel_listbox.insert(tk.END, display_text)
            
            success_msg = f"Loaded {len([n for n in app_instance.excel_names if n])} names from sheet '{selected_sheet}' (column B, starting from row 15)"
            if has_new_names:
                new_names_count = len([n for n in app_instance.excel_new_names if n])
                success_msg += f" and {new_names_count} new names from column C"
            messagebox.showinfo("Success", success_msg)
            
        except Exception as e:
            print(f"Error loading Excel file: {str(e)}")
            
            # Try to get sheet names for better error reporting
            try:
                if file_path.lower().endswith('.xlsm'):
                    excel_file = pd.ExcelFile(file_path, engine='openpyxl')
                elif file_path.lower().endswith('.xls'):
                    excel_file = pd.ExcelFile(file_path, engine='xlrd')
                else:
                    excel_file = pd.ExcelFile(file_path, engine='openpyxl')
                
                sheet_names = excel_file.sheet_names
                print(f"Available sheets: {sheet_names}")
                
                error_msg = f"Error loading Excel sheet '{selected_sheet}': {str(e)}\n\n"
                error_msg += f"Available sheets in file: {', '.join(sheet_names)}\n"
                error_msg += "Make sure:\n"
                error_msg += f"- Sheet '{selected_sheet}' exists and has data\n"
                error_msg += "- The sheet has data in column B from row 15 onwards\n"
                error_msg += "- The file is not password protected"
                
                messagebox.showerror("Error", error_msg)
                
            except Exception as e2:
                messagebox.showerror("Error", f"Error loading Excel file: {str(e)}\nAdditional error when reading file info: {str(e2)}\n\nMake sure the file is a valid Excel file and not corrupted.")