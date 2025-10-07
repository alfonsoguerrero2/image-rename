"""
UI Helpers Module
Contains all UI-related helper methods for updating displays,
managing interface elements, and handling user interactions.
"""

import tkinter as tk
from tkinter import ttk


class UIHelpers:
    """Class containing all UI helper methods"""
    
    @staticmethod
    def update_score_label(app_instance, *args):
        """Update the score label to show current minimum score"""
        app_instance.score_label.config(text=f"{app_instance.min_score_var.get()}%")
    
    @staticmethod
    def update_matches_display(app_instance):
        """Update the matches display with custom rows and unmatch buttons"""
        # Clear existing match rows (keep header)
        for widget in app_instance.matches_scrollable_frame.winfo_children():
            if int(widget.grid_info().get('row', 0)) > 1:  # Keep header (row 0) and separator (row 1)
                widget.destroy()
        
        # Add new matches starting from row 2
        for i, match in enumerate(app_instance.matches):
            row_num = i + 2  # Start after header and separator
            
            # Create frame for this match row
            match_frame = ttk.Frame(app_instance.matches_scrollable_frame)
            match_frame.grid(row=row_num, column=0, sticky=(tk.W, tk.E), padx=5, pady=1)
            match_frame.columnconfigure(0, weight=2)  # Image File
            match_frame.columnconfigure(1, weight=2)  # Excel Name  
            match_frame.columnconfigure(2, weight=2)  # New Name
            match_frame.columnconfigure(3, weight=1)  # Score
            match_frame.columnconfigure(4, weight=1)  # Action
            match_frame.columnconfigure(5, weight=1)  # Unmatch button
            
            # Determine background color based on score
            if match['score'] == 100.0:
                bg_color = "#e8f5e8"  # Light green for perfect matches
            elif match['score'] >= 90.0:
                bg_color = "#fff5e8"  # Light orange for very good matches
            else:
                bg_color = "#ffe8e8"  # Light red for questionable matches
            
            # Configure frame background
            match_frame.configure(style="Match.TFrame")
            
            # Image File
            image_label = ttk.Label(match_frame, text=match['image_file'], 
                                  font=("Arial", 9), width=25)
            image_label.grid(row=0, column=0, sticky="w", padx=5)
            
            # Excel Name
            excel_label = ttk.Label(match_frame, text=match['excel_name'], 
                                  font=("Arial", 9), width=25)
            excel_label.grid(row=0, column=1, sticky="w", padx=5)
            
            # New Name
            new_name = match.get('new_name', '') or ''
            new_name_label = ttk.Label(match_frame, text=new_name, 
                                     font=("Arial", 9), width=25)
            new_name_label.grid(row=0, column=2, sticky="w", padx=5)
            
            # Score with color coding
            score_text = f"{match['score']}%"
            if match['score'] == 100.0:
                score_color = "green"
            elif match['score'] >= 90.0:
                score_color = "orange"
            else:
                score_color = "red"
            
            score_label = ttk.Label(match_frame, text=score_text, 
                                  font=("Arial", 9, "bold"), foreground=score_color)
            score_label.grid(row=0, column=3, sticky="w", padx=5)
            
            # Action
            action_label = ttk.Label(match_frame, text=match['action'], 
                                   font=("Arial", 9))
            action_label.grid(row=0, column=4, sticky="w", padx=5)
            
            # Unmatch button
            unmatch_btn = ttk.Button(match_frame, text="❌", width=3,
                                   command=lambda idx=i: app_instance.mark_as_unmatched(idx))
            unmatch_btn.grid(row=0, column=5, sticky="w", padx=5)
            
            # Add tooltip for unmatch button
            def on_enter(event, btn=unmatch_btn):
                btn.configure(style="Hover.TButton")
            def on_leave(event, btn=unmatch_btn):
                btn.configure(style="TButton")
                
            unmatch_btn.bind("<Enter>", on_enter)
            unmatch_btn.bind("<Leave>", on_leave)
        
        # Configure scrollable frame
        app_instance.matches_scrollable_frame.columnconfigure(0, weight=1)
        
        # Update scroll region
        app_instance.matches_canvas.update_idletasks()
        app_instance.matches_canvas.configure(scrollregion=app_instance.matches_canvas.bbox("all"))
    
    @staticmethod
    def update_unmatched_display(app_instance):
        """Update the unmatched images listbox and label"""
        # Clear existing items
        app_instance.unmatched_listbox.delete(0, tk.END)
        
        # Add unmatched images
        if hasattr(app_instance, 'unmatched_images') and app_instance.unmatched_images:
            for unmatched in app_instance.unmatched_images:
                display_text = f"{unmatched['image_file']} (Best: {unmatched['best_candidate']} - {unmatched['score']}%)"
                app_instance.unmatched_listbox.insert(tk.END, display_text)
            
            # Update label
            count = len(app_instance.unmatched_images)
            app_instance.unmatched_label.config(
                text=f"{count} unmatched image{'s' if count != 1 else ''} - Try lowering the threshold",
                foreground="orange"
            )
        else:
            # No unmatched images
            app_instance.unmatched_label.config(
                text="No unmatched images - All images found matches!",
                foreground="green"
            )
    
    @staticmethod
    def update_tab_titles(app_instance):
        """Update tab titles to show counts"""
        matches_count = len(app_instance.matches) if hasattr(app_instance, 'matches') else 0
        unmatched_count = len(app_instance.unmatched_images) if hasattr(app_instance, 'unmatched_images') else 0
        
        # Update tab titles
        app_instance.notebook.tab(2, text=f"Matches ({matches_count})")
        
        if unmatched_count > 0:
            app_instance.notebook.tab(3, text=f"Unmatched Images ({unmatched_count})")
        else:
            app_instance.notebook.tab(3, text="Unmatched Images")
    
    @staticmethod
    def clear_all(app_instance):
        """Clear all data and reset the application"""
        app_instance.image_folder_path.set("")
        app_instance.excel_file_path.set("")
        app_instance.output_folder_path.set("")
        app_instance.image_files = []
        app_instance.excel_names = []
        app_instance.matches = []
        app_instance.unmatched_images = []
        
        app_instance.images_listbox.delete(0, tk.END)
        app_instance.excel_listbox.delete(0, tk.END)
        UIHelpers.update_matches_display(app_instance)
        UIHelpers.update_unmatched_display(app_instance)
    
    @staticmethod
    def refresh_image_list(app_instance):
        """Refresh the image files listbox"""
        app_instance.images_listbox.delete(0, tk.END)
        for image_file in sorted(app_instance.image_files):
            app_instance.images_listbox.insert(tk.END, image_file)
    
    @staticmethod
    def refresh_excel_list(app_instance):
        """Refresh the Excel names listbox"""
        app_instance.excel_listbox.delete(0, tk.END)
        for name in app_instance.excel_names:
            app_instance.excel_listbox.insert(tk.END, name)
    
    @staticmethod
    def get_selected_image(app_instance):
        """Get currently selected image from listbox"""
        selection = app_instance.images_listbox.curselection()
        if selection:
            index = selection[0]
            return app_instance.images_listbox.get(index)
        return None
    
    @staticmethod
    def get_selected_excel_name(app_instance):
        """Get currently selected Excel name from listbox"""
        selection = app_instance.excel_listbox.curselection()
        if selection:
            index = selection[0]
            return app_instance.excel_listbox.get(index)
        return None