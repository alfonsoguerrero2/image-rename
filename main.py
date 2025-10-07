import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
import os
import pandas as pd
from PIL import Image
from fuzzywuzzy import fuzz, process
import shutil
from pathlib import Path

# Import our custom modules
from methods.file_operations import FileOperations
from methods.matching import MatchingOperations
from methods.ui_helpers import UIHelpers
from methods.rename_operations import RenameOperations

class ImageRenameApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Image Rename Tool")
        self.root.geometry("1000x700")
        self.root.resizable(True, True)
        
        # Variables to store selected paths and data
        self.image_folder_path = tk.StringVar()
        self.excel_file_path = tk.StringVar()
        self.output_folder_path = tk.StringVar()
        self.selected_sheet = None
        self.image_files = []
        self.excel_names = []
        self.matches = []
        self.unmatched_images = []
        
        self.setup_ui()
    
    def setup_ui(self):
        # Main frame
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configure grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        
        # Title
        title_label = ttk.Label(main_frame, text="Image Rename Tool", 
                               font=("Arial", 16, "bold"))
        title_label.grid(row=0, column=0, columnspan=3, pady=(0, 20))
        
        # Section 1: Image Folder Selection
        ttk.Label(main_frame, text="1. Select Image Folder:", 
                 font=("Arial", 12, "bold")).grid(row=1, column=0, sticky=tk.W, pady=(0, 5))
        
        folder_frame = ttk.Frame(main_frame)
        folder_frame.grid(row=2, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(0, 10))
        folder_frame.columnconfigure(1, weight=1)
        
        ttk.Button(folder_frame, text="Browse Folder", 
                  command=lambda: FileOperations.select_image_folder(self)).grid(row=0, column=0, padx=(0, 10))
        
        ttk.Entry(folder_frame, textvariable=self.image_folder_path, 
                 state="readonly").grid(row=0, column=1, sticky=(tk.W, tk.E))
        
        # Section 2: Excel File Selection
        ttk.Label(main_frame, text="2. Select Excel File:", 
                 font=("Arial", 12, "bold")).grid(row=3, column=0, sticky=tk.W, pady=(10, 5))
        
        excel_frame = ttk.Frame(main_frame)
        excel_frame.grid(row=4, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(0, 10))
        excel_frame.columnconfigure(1, weight=1)
        
        ttk.Button(excel_frame, text="Browse Excel File", 
                  command=lambda: FileOperations.select_excel_file(self)).grid(row=0, column=0, padx=(0, 10))
        
        ttk.Entry(excel_frame, textvariable=self.excel_file_path, 
                 state="readonly").grid(row=0, column=1, sticky=(tk.W, tk.E))
        
        # Section 3: Output Folder Selection
        ttk.Label(main_frame, text="3. Select Output Folder:", 
                 font=("Arial", 12, "bold")).grid(row=5, column=0, sticky=tk.W, pady=(10, 5))
        
        output_frame = ttk.Frame(main_frame)
        output_frame.grid(row=6, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(0, 10))
        output_frame.columnconfigure(1, weight=1)
        
        ttk.Button(output_frame, text="Browse Output Folder", 
                  command=lambda: FileOperations.select_output_folder(self)).grid(row=0, column=0, padx=(0, 10))
        
        ttk.Entry(output_frame, textvariable=self.output_folder_path, 
                 state="readonly").grid(row=0, column=1, sticky=(tk.W, tk.E))
        
        # Section 4: Match button and settings
        match_frame = ttk.Frame(main_frame)
        match_frame.grid(row=7, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(10, 10))
        
        ttk.Button(match_frame, text="Find Matches", 
                  command=lambda: self.find_matches_wrapper()).grid(row=0, column=0, padx=(0, 20))
        
        ttk.Label(match_frame, text="Minimum Match Score:").grid(row=0, column=1, padx=(0, 5))
        self.min_score_var = tk.IntVar(value=70)
        ttk.Scale(match_frame, from_=50, to=100, variable=self.min_score_var, 
                 orient=tk.HORIZONTAL, length=150).grid(row=0, column=2, padx=(0, 10))
        
        self.score_label = ttk.Label(match_frame, text="70%")
        self.score_label.grid(row=0, column=3)
        self.min_score_var.trace('w', lambda *args: UIHelpers.update_score_label(self, *args))
        
        # Section 5: Results display
        ttk.Label(main_frame, text="4. Matching Results:", 
                 font=("Arial", 12, "bold")).grid(row=8, column=0, sticky=tk.W, pady=(10, 5))
        
        # Create notebook for tabbed interface
        self.notebook = ttk.Notebook(main_frame)
        self.notebook.grid(row=9, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))
        main_frame.rowconfigure(9, weight=1)
        
        # Tab 1: Image Files
        self.images_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.images_frame, text="Image Files")
        
        # Tab 2: Excel Names
        self.excel_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.excel_frame, text="Excel Names")
        
        # Tab 3: Matches
        self.matches_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.matches_frame, text="Matches")
        
        # Tab 4: Unmatched Images
        self.unmatched_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.unmatched_frame, text="Unmatched Images")
        
        self.setup_tabs()
        
        # Section 6: Action buttons
        action_frame = ttk.Frame(main_frame)
        action_frame.grid(row=10, column=0, columnspan=3, pady=(10, 0))
        
        ttk.Button(action_frame, text="Preview Copy", 
                  command=lambda: RenameOperations.preview_rename(self)).grid(row=0, column=0, padx=(0, 10))
        
        ttk.Button(action_frame, text="Execute Copy", 
                  command=lambda: RenameOperations.execute_rename(self)).grid(row=0, column=1, padx=(0, 10))
        
        ttk.Button(action_frame, text="Clear All", 
                  command=lambda: UIHelpers.clear_all(self)).grid(row=0, column=2)
    
    def setup_tabs(self):
        # Images tab
        self.images_listbox = tk.Listbox(self.images_frame)
        images_scrollbar = ttk.Scrollbar(self.images_frame, orient="vertical", 
                                       command=self.images_listbox.yview)
        self.images_listbox.configure(yscrollcommand=images_scrollbar.set)
        
        self.images_listbox.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        images_scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        self.images_frame.columnconfigure(0, weight=1)
        self.images_frame.rowconfigure(0, weight=1)
        
        # Excel names tab
        self.excel_listbox = tk.Listbox(self.excel_frame)
        excel_scrollbar = ttk.Scrollbar(self.excel_frame, orient="vertical", 
                                      command=self.excel_listbox.yview)
        self.excel_listbox.configure(yscrollcommand=excel_scrollbar.set)
        
        self.excel_listbox.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        excel_scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        self.excel_frame.columnconfigure(0, weight=1)
        self.excel_frame.rowconfigure(0, weight=1)
        
        # Matches tab - using scrollable frame with custom rows
        # Create canvas and scrollbar for matches
        self.matches_canvas = tk.Canvas(self.matches_frame)
        matches_scrollbar = ttk.Scrollbar(self.matches_frame, orient="vertical", 
                                        command=self.matches_canvas.yview)
        self.matches_scrollable_frame = ttk.Frame(self.matches_canvas)
        
        self.matches_scrollable_frame.bind(
            "<Configure>",
            lambda e: self.matches_canvas.configure(scrollregion=self.matches_canvas.bbox("all"))
        )
        
        self.matches_canvas.create_window((0, 0), window=self.matches_scrollable_frame, anchor="nw")
        self.matches_canvas.configure(yscrollcommand=matches_scrollbar.set)
        
        self.matches_canvas.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        matches_scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        
        # Add header row for matches
        self.create_matches_header()
        
        # Add Copy with New Names button below the matches
        batch_rename_button = ttk.Button(self.matches_frame, text="Copy with New Names", 
                                       command=self.batch_rename_wrapper)
        batch_rename_button.grid(row=1, column=0, columnspan=2, pady=10)
        
        self.matches_frame.columnconfigure(0, weight=1)
        self.matches_frame.rowconfigure(0, weight=1)
        
        # Unmatched images tab
        self.unmatched_listbox = tk.Listbox(self.unmatched_frame)
        unmatched_scrollbar = ttk.Scrollbar(self.unmatched_frame, orient="vertical", 
                                          command=self.unmatched_listbox.yview)
        self.unmatched_listbox.configure(yscrollcommand=unmatched_scrollbar.set)
        
        self.unmatched_listbox.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        unmatched_scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        self.unmatched_frame.columnconfigure(0, weight=1)
        self.unmatched_frame.rowconfigure(0, weight=1)
        
        # Add a label to show count of unmatched images
        self.unmatched_label = ttk.Label(self.unmatched_frame, text="No unmatched images", 
                                       font=("Arial", 10), foreground="gray")
        self.unmatched_label.grid(row=1, column=0, columnspan=2, pady=5)
    
    def find_matches_wrapper(self):
        """Wrapper method to handle UI updates after matching"""
        MatchingOperations.find_matches(self)
        UIHelpers.update_matches_display(self)
        UIHelpers.update_unmatched_display(self)
        UIHelpers.update_tab_titles(self)
    
    def batch_rename_wrapper(self):
        """Wrapper method to handle batch renaming of all matches"""
        RenameOperations.batch_rename_all_matches(self)
    
    def create_matches_header(self):
        """Create header row for matches display"""
        header_frame = ttk.Frame(self.matches_scrollable_frame)
        header_frame.grid(row=0, column=0, sticky=(tk.W, tk.E), padx=5, pady=2)
        header_frame.columnconfigure(0, weight=2)  # Image File
        header_frame.columnconfigure(1, weight=2)  # Excel Name  
        header_frame.columnconfigure(2, weight=2)  # New Name
        header_frame.columnconfigure(3, weight=1)  # Score
        header_frame.columnconfigure(4, weight=1)  # Action
        header_frame.columnconfigure(5, weight=1)  # Unmatch button
        
        ttk.Label(header_frame, text="Image File", font=("Arial", 10, "bold")).grid(row=0, column=0, sticky="w", padx=5)
        ttk.Label(header_frame, text="Excel Name", font=("Arial", 10, "bold")).grid(row=0, column=1, sticky="w", padx=5)
        ttk.Label(header_frame, text="New Name", font=("Arial", 10, "bold")).grid(row=0, column=2, sticky="w", padx=5)
        ttk.Label(header_frame, text="Score", font=("Arial", 10, "bold")).grid(row=0, column=3, sticky="w", padx=5)
        ttk.Label(header_frame, text="Action", font=("Arial", 10, "bold")).grid(row=0, column=4, sticky="w", padx=5)
        ttk.Label(header_frame, text="Unmatch", font=("Arial", 10, "bold")).grid(row=0, column=5, sticky="w", padx=5)
        
        # Add separator
        ttk.Separator(self.matches_scrollable_frame, orient='horizontal').grid(row=1, column=0, sticky=(tk.W, tk.E), pady=2)
    
    def mark_as_unmatched(self, match_index):
        """Mark a specific match as unmatched and move it to unmatched section"""
        if 0 <= match_index < len(self.matches):
            # Get the match to move
            match_to_move = self.matches.pop(match_index)
            
            # Create unmatched entry
            unmatched_info = {
                'image_file': match_to_move['image_file'],
                'best_candidate': match_to_move['excel_name'],
                'score': match_to_move['score'],
                'reason': f"Manually marked as unmatched (was {match_to_move['score']}% match)"
            }
            
            # Add to unmatched list
            if not hasattr(self, 'unmatched_images'):
                self.unmatched_images = []
            self.unmatched_images.append(unmatched_info)
            
            # Refresh displays
            UIHelpers.update_matches_display(self)
            UIHelpers.update_unmatched_display(self)
            UIHelpers.update_tab_titles(self)

def main():
    root = tk.Tk()
    app = ImageRenameApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
