"""
UI Helpers Module
Contains all UI-related helper methods for updating displays,
managing interface elements, and handling user interactions.
"""

import tkinter as tk


class UIHelpers:
    """Class containing all UI helper methods"""
    
    @staticmethod
    def update_score_label(app_instance, *args):
        """Update the score label to show current minimum score"""
        app_instance.score_label.config(text=f"{app_instance.min_score_var.get()}%")
    
    @staticmethod
    def update_matches_display(app_instance):
        """Update the matches treeview"""
        # Clear existing items
        for item in app_instance.matches_tree.get_children():
            app_instance.matches_tree.delete(item)
        
        # Add new matches
        for match in app_instance.matches:
            app_instance.matches_tree.insert('', tk.END, values=(
                match['image_file'],
                match['excel_name'],
                f"{match['score']}%",
                match['action']
            ))
    
    @staticmethod
    def clear_all(app_instance):
        """Clear all data and reset the application"""
        app_instance.image_folder_path.set("")
        app_instance.excel_file_path.set("")
        app_instance.image_files = []
        app_instance.excel_names = []
        app_instance.matches = []
        
        app_instance.images_listbox.delete(0, tk.END)
        app_instance.excel_listbox.delete(0, tk.END)
        UIHelpers.update_matches_display(app_instance)
    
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