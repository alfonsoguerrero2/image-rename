"""
Rename Operations Module
Handles all file renaming operations including preview functionality
and actual file renaming with error handling.
"""

import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
from pathlib import Path


class RenameOperations:
    """Class containing all rename operation methods"""
    
    @staticmethod
    def preview_rename(app_instance):
        """Preview what the rename operation will do"""
        if not app_instance.matches:
            messagebox.showwarning("Warning", "No matches found. Please find matches first.")
            return
        
        preview_window = tk.Toplevel(app_instance.root)
        preview_window.title("Rename Preview")
        preview_window.geometry("600x400")
        
        # Create text widget with scrollbar
        text_frame = ttk.Frame(preview_window)
        text_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        preview_text = scrolledtext.ScrolledText(text_frame, wrap=tk.WORD)
        preview_text.pack(fill=tk.BOTH, expand=True)
        
        # Generate preview text
        preview_content = "RENAME PREVIEW:\n\n"
        for match in app_instance.matches:
            image_path = Path(app_instance.image_folder_path.get()) / match['image_file']
            new_name = match['excel_name'] + image_path.suffix
            preview_content += f"'{match['image_file']}' → '{new_name}' (Score: {match['score']}%)\n"
        
        preview_text.insert(tk.END, preview_content)
        preview_text.config(state=tk.DISABLED)
    
    @staticmethod
    def execute_rename(app_instance):
        """Execute the rename operation"""
        if not app_instance.matches:
            messagebox.showwarning("Warning", "No matches found. Please find matches first.")
            return
        
        # Confirm action
        result = messagebox.askyesno(
            "Confirm Rename",
            f"This will rename {len(app_instance.matches)} files. This action cannot be undone. Continue?"
        )
        
        if not result:
            return
        
        successful_renames = 0
        errors = []
        
        try:
            for match in app_instance.matches:
                old_path = Path(app_instance.image_folder_path.get()) / match['image_file']
                new_name = match['excel_name'] + old_path.suffix
                new_path = old_path.parent / new_name
                
                try:
                    # Check if target file already exists
                    if new_path.exists():
                        errors.append(f"Target file '{new_name}' already exists")
                        continue
                    
                    old_path.rename(new_path)
                    successful_renames += 1
                    
                except Exception as e:
                    errors.append(f"Error renaming '{match['image_file']}': {str(e)}")
            
            # Show results
            message = f"Successfully renamed {successful_renames} files."
            if errors:
                message += f"\n\nErrors encountered:\n" + "\n".join(errors)
            
            messagebox.showinfo("Rename Complete", message)
            
            # Refresh the image files list and clear matches
            from .file_operations import FileOperations
            from .ui_helpers import UIHelpers
            
            FileOperations.load_image_files(app_instance)
            app_instance.matches = []
            UIHelpers.update_matches_display(app_instance)
            
        except Exception as e:
            messagebox.showerror("Error", f"Unexpected error during rename: {str(e)}")
    
    @staticmethod
    def validate_rename_safety(app_instance):
        """
        Validate if rename operation is safe to execute
        
        Returns:
            tuple: (is_safe, warnings_list)
        """
        if not app_instance.matches:
            return False, ["No matches found"]
        
        warnings = []
        new_names = []
        
        for match in app_instance.matches:
            new_name = match['excel_name'] + Path(match['image_file']).suffix
            
            # Check for duplicate new names
            if new_name in new_names:
                warnings.append(f"Duplicate target name: {new_name}")
            new_names.append(new_name)
            
            # Check if target file already exists
            target_path = Path(app_instance.image_folder_path.get()) / new_name
            if target_path.exists():
                warnings.append(f"Target file already exists: {new_name}")
        
        return len(warnings) == 0, warnings
    
    @staticmethod
    def generate_rename_report(app_instance):
        """
        Generate a detailed report of what will be renamed
        
        Returns:
            str: Formatted report string
        """
        if not app_instance.matches:
            return "No matches to report."
        
        report = f"RENAME REPORT\n{'='*50}\n\n"
        report += f"Total files to rename: {len(app_instance.matches)}\n"
        report += f"Source folder: {app_instance.image_folder_path.get()}\n\n"
        
        # Check for safety issues
        is_safe, warnings = RenameOperations.validate_rename_safety(app_instance)
        
        if warnings:
            report += "⚠️  WARNINGS:\n"
            for warning in warnings:
                report += f"   • {warning}\n"
            report += "\n"
        
        report += "RENAME OPERATIONS:\n"
        report += "-" * 30 + "\n"
        
        for i, match in enumerate(app_instance.matches, 1):
            old_name = match['image_file']
            new_name = match['excel_name'] + Path(old_name).suffix
            score = match['score']
            
            report += f"{i:2d}. '{old_name}'\n"
            report += f"    → '{new_name}' (Match: {score}%)\n\n"
        
        return report