"""
Rename Operations Module
Handles all file renaming operations including preview functionality
and actual file renaming with error handling.
"""

import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
from pathlib import Path
import shutil


class RenameOperations:
    """Class containing all rename operation methods"""
    
    @staticmethod
    def preview_rename(app_instance):
        """Preview what the copy operation will do"""
        if not app_instance.matches:
            messagebox.showwarning("Warning", "No matches found. Please find matches first.")
            return
        
        if not app_instance.output_folder_path.get():
            messagebox.showwarning("Warning", "Please select an output folder first.")
            return
        
        preview_window = tk.Toplevel(app_instance.root)
        preview_window.title("Copy Preview")
        preview_window.geometry("600x400")
        
        # Create text widget with scrollbar
        text_frame = ttk.Frame(preview_window)
        text_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        preview_text = scrolledtext.ScrolledText(text_frame, wrap=tk.WORD)
        preview_text.pack(fill=tk.BOTH, expand=True)
        
        # Generate preview text
        preview_content = f"COPY PREVIEW:\n\n"
        preview_content += f"Output folder: {app_instance.output_folder_path.get()}\n\n"
        
        for match in app_instance.matches:
            source_path = Path(app_instance.image_folder_path.get()) / match['image_file']
            if match.get('new_name'):
                new_name = match['new_name'] + source_path.suffix
            else:
                new_name = match['excel_name'] + source_path.suffix
            
            target_path = Path(app_instance.output_folder_path.get()) / new_name
            preview_content += f"Copy: '{match['image_file']}' → '{new_name}' (Score: {match['score']}%)\n"
            preview_content += f"To: {target_path}\n\n"
        
        preview_text.insert(tk.END, preview_content)
        preview_text.config(state=tk.DISABLED)
    
    @staticmethod
    def execute_rename(app_instance):
        """Execute the copy operation"""
        if not app_instance.matches:
            messagebox.showwarning("Warning", "No matches found. Please find matches first.")
            return
        
        if not app_instance.output_folder_path.get():
            messagebox.showwarning("Warning", "Please select an output folder first.")
            return
        
        # Confirm action
        result = messagebox.askyesno(
            "Confirm Copy",
            f"This will copy {len(app_instance.matches)} files to the output folder. Continue?"
        )
        
        if not result:
            return
        
        # Create output folder if it doesn't exist
        output_folder = Path(app_instance.output_folder_path.get())
        try:
            output_folder.mkdir(parents=True, exist_ok=True)
        except Exception as e:
            messagebox.showerror("Error", f"Failed to create output folder: {str(e)}")
            return
        
        successful_copies = 0
        errors = []
        used_names = {}  # Track used filenames to handle duplicates
        
        try:
            for match in app_instance.matches:
                source_path = Path(app_instance.image_folder_path.get()) / match['image_file']
                
                # Use new name if available, otherwise use excel name
                if match.get('new_name'):
                    base_new_name = match['new_name']
                else:
                    base_new_name = match['excel_name']
                
                file_extension = source_path.suffix
                
                # Handle duplicate names by adding counter
                if base_new_name in used_names:
                    used_names[base_new_name] += 1
                    new_name = f"{base_new_name}_{used_names[base_new_name]}{file_extension}"
                else:
                    used_names[base_new_name] = 0
                    new_name = base_new_name + file_extension
                
                target_path = output_folder / new_name
                
                try:
                    # Check if source file exists
                    if not source_path.exists():
                        errors.append(f"Source file not found: '{match['image_file']}'")
                        continue
                    
                    # Double-check if target file already exists (shouldn't happen with our logic)
                    counter = 1
                    while target_path.exists():
                        new_name = f"{base_new_name}_{counter}{file_extension}"
                        target_path = output_folder / new_name
                        counter += 1
                    
                    shutil.copy2(source_path, target_path)
                    successful_copies += 1
                    
                    if used_names[base_new_name] > 0:
                        print(f"Renamed duplicate: '{match['image_file']}' -> '{new_name}'")
                    
                except Exception as e:
                    errors.append(f"Error copying '{match['image_file']}': {str(e)}")
            
            # Show results
            duplicates_handled = sum(1 for count in used_names.values() if count > 0)
            message = f"Successfully copied {successful_copies} files to output folder."
            
            if duplicates_handled > 0:
                message += f"\n\nHandled {duplicates_handled} duplicate names by adding counters."
            
            if errors:
                message += f"\n\nErrors encountered:\n" + "\n".join(errors)
            
            messagebox.showinfo("Copy Complete", message)
            
        except Exception as e:
            messagebox.showerror("Error", f"Unexpected error during copy: {str(e)}")
    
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
    
    @staticmethod
    def batch_rename_all_matches(app_instance):
        """Copy all matched images with new names to output folder"""
        if not app_instance.matches:
            messagebox.showwarning("Warning", "No matches found. Please find matches first.")
            return
        
        # Check if output folder is selected
        if not app_instance.output_folder_path.get():
            messagebox.showwarning("Warning", "Please select an output folder first.")
            return
        
        # Check if any matches have new names
        matches_with_new_names = [match for match in app_instance.matches if match.get('new_name')]
        
        if not matches_with_new_names:
            messagebox.showwarning("Warning", "No new names found in Excel column C. Cannot perform copy operation.")
            return
        
        # Show preview with new names
        preview_window = tk.Toplevel(app_instance.root)
        preview_window.title("Copy Images Preview")
        preview_window.geometry("700x500")
        preview_window.transient(app_instance.root)
        preview_window.grab_set()
        
        # Main frame
        main_frame = ttk.Frame(preview_window)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Title
        title_label = ttk.Label(main_frame, text="Copy Images with New Names Preview", 
                               font=("Arial", 14, "bold"))
        title_label.pack(pady=(0, 10))
        
        # Info
        info_text = f"Found {len(matches_with_new_names)} files with new names from Excel column C"
        if len(matches_with_new_names) < len(app_instance.matches):
            skipped = len(app_instance.matches) - len(matches_with_new_names)
            info_text += f"\n{skipped} matches will be skipped (no new name in column C)"
        
        info_label = ttk.Label(main_frame, text=info_text, 
                              font=("Arial", 10), foreground="blue")
        info_label.pack(pady=(0, 5))
        
        # Output folder info
        output_info = f"Output folder: {app_instance.output_folder_path.get()}"
        output_label = ttk.Label(main_frame, text=output_info, 
                                font=("Arial", 10), foreground="green")
        output_label.pack(pady=(0, 10))
        
        # Create scrollable text widget for preview
        text_frame = ttk.Frame(main_frame)
        text_frame.pack(fill=tk.BOTH, expand=True)
        
        preview_text = scrolledtext.ScrolledText(text_frame, wrap=tk.WORD, height=15)
        preview_text.pack(fill=tk.BOTH, expand=True)
        
        # Generate preview content
        preview_content = "COPY OPERATIONS:\n\n"
        output_folder = Path(app_instance.output_folder_path.get())
        
        # Pre-process to handle duplicates in preview
        used_names = {}
        processed_matches = []
        
        for i, match in enumerate(matches_with_new_names, 1):
            source_path = Path(app_instance.image_folder_path.get()) / match['image_file']
            base_new_name = match['new_name']
            file_extension = source_path.suffix
            
            # Handle duplicate names by adding counter
            if base_new_name in used_names:
                used_names[base_new_name] += 1
                new_name = f"{base_new_name}_{used_names[base_new_name]}{file_extension}"
            else:
                used_names[base_new_name] = 0
                new_name = base_new_name + file_extension
            
            target_path = output_folder / new_name
            
            preview_content += f"{i:2d}. Copy: '{match['image_file']}'\n"
            preview_content += f"    To: '{new_name}' (Score: {match['score']}%)\n"
            if used_names[base_new_name] > 0:
                preview_content += f"    Note: Renamed to avoid duplicate (original: {base_new_name}{file_extension})\n"
            preview_content += f"    Target: {target_path}\n\n"
            
            processed_matches.append((match, new_name, target_path))
        
        # Check for potential issues
        warnings = []
        
        # Check if any target files already exist
        for match, new_name, target_path in processed_matches:
            if target_path.exists():
                warnings.append(f"Target file already exists in output folder: {new_name}")
        
        # Check if output folder exists
        if not output_folder.exists():
            warnings.append(f"Output folder does not exist: {output_folder}")
        
        # Report duplicate handling
        duplicates_count = sum(1 for count in used_names.values() if count > 0)
        if duplicates_count > 0:
            preview_content += f"📝 Note: {duplicates_count} duplicate name(s) will be automatically renamed with counters.\n\n"
        
        if warnings:
            preview_content += "\n⚠️  WARNINGS:\n"
            for warning in warnings:
                preview_content += f"   • {warning}\n"
        
        preview_text.insert(tk.END, preview_content)
        preview_text.config(state=tk.DISABLED)
        
        # Buttons frame
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(pady=(10, 0))
        
        def execute_copy_operation():
            """Execute the copy operation"""
            preview_window.destroy()
            
            # Confirm action
            confirm_msg = f"This will copy {len(matches_with_new_names)} images with new names to the output folder.\n\n"
            confirm_msg += f"Output folder: {app_instance.output_folder_path.get()}\n\n"
            confirm_msg += "Continue?"
            
            result = messagebox.askyesno("Confirm Copy Operation", confirm_msg)
            if not result:
                return
            
            # Create output folder if it doesn't exist
            output_folder = Path(app_instance.output_folder_path.get())
            try:
                output_folder.mkdir(parents=True, exist_ok=True)
            except Exception as e:
                messagebox.showerror("Error", f"Failed to create output folder: {str(e)}")
                return
            
            successful_copies = 0
            errors = []
            used_names = {}  # Track used filenames to handle duplicates
            
            try:
                for match in matches_with_new_names:
                    source_path = Path(app_instance.image_folder_path.get()) / match['image_file']
                    base_new_name = match['new_name']
                    file_extension = source_path.suffix
                    
                    # Handle duplicate names by adding counter
                    if base_new_name in used_names:
                        used_names[base_new_name] += 1
                        new_name = f"{base_new_name}_{used_names[base_new_name]}{file_extension}"
                    else:
                        used_names[base_new_name] = 0
                        new_name = base_new_name + file_extension
                    
                    target_path = output_folder / new_name
                    
                    try:
                        # Check if source file exists
                        if not source_path.exists():
                            errors.append(f"Source file not found: '{match['image_file']}'")
                            continue
                        
                        # Double-check if target file already exists (shouldn't happen with our logic)
                        counter = 1
                        while target_path.exists():
                            new_name = f"{base_new_name}_{counter}{file_extension}"
                            target_path = output_folder / new_name
                            counter += 1
                        
                        # Copy the file
                        shutil.copy2(source_path, target_path)
                        successful_copies += 1
                        
                        if used_names[base_new_name] > 0:
                            print(f"Renamed duplicate: '{match['image_file']}' -> '{new_name}'")
                        
                    except Exception as e:
                        errors.append(f"Error copying '{match['image_file']}': {str(e)}")
                
                # Show results
                duplicates_handled = sum(1 for count in used_names.values() if count > 0)
                message = f"Successfully copied {successful_copies} files with new names to output folder."
                
                if duplicates_handled > 0:
                    message += f"\n\nHandled {duplicates_handled} duplicate names by adding counters."
                
                if errors:
                    message += f"\n\nErrors encountered:\n" + "\n".join(errors)
                
                messagebox.showinfo("Copy Operation Complete", message)
                
            except Exception as e:
                messagebox.showerror("Error", f"Unexpected error during copy operation: {str(e)}")
        
        def cancel_copy():
            """Cancel the copy operation"""
            preview_window.destroy()
        
        # Add buttons
        ttk.Button(button_frame, text="Execute Copy Operation", 
                  command=execute_copy_operation).pack(side=tk.LEFT, padx=(0, 10))
        ttk.Button(button_frame, text="Cancel", 
                  command=cancel_copy).pack(side=tk.LEFT)