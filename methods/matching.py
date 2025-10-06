"""
Matching Module
Handles fuzzy string matching algorithms to match image files 
with Excel names using various scoring methods.
"""

from tkinter import messagebox
from fuzzywuzzy import fuzz, process
from pathlib import Path


class MatchingOperations:
    """Class containing all matching algorithm methods"""
    
    @staticmethod
    def find_matches(app_instance):
        """Find matches between image files and Excel names"""
        if not app_instance.image_files:
            messagebox.showwarning("Warning", "Please select an image folder first")
            return
        
        if not app_instance.excel_names:
            messagebox.showwarning("Warning", "Please select an Excel file first")
            return
        
        app_instance.matches = []
        min_score = app_instance.min_score_var.get()
        
        try:
            for image_file in app_instance.image_files:
                # Remove extension for matching
                image_name = Path(image_file).stem
                
                # Find best match
                best_match = process.extractOne(image_name, app_instance.excel_names, scorer=fuzz.ratio)
                
                if best_match and best_match[1] >= min_score:
                    app_instance.matches.append({
                        'image_file': image_file,
                        'excel_name': best_match[0],
                        'score': best_match[1],
                        'action': 'Rename'
                    })
            
            # Update matches tree - will be called from main app
            # Note: UI update is handled by the calling method to avoid circular imports
            
            messagebox.showinfo("Matches Found", f"Found {len(app_instance.matches)} matches above {min_score}% similarity")
            
        except Exception as e:
            messagebox.showerror("Error", f"Error finding matches: {str(e)}")
    
    @staticmethod
    def get_custom_match(image_name, excel_names, scorer=fuzz.ratio, min_score=70):
        """
        Get custom match with specified parameters
        
        Args:
            image_name (str): Name of image file (without extension)
            excel_names (list): List of names from Excel file
            scorer: Fuzzy matching scorer function
            min_score (int): Minimum score threshold
            
        Returns:
            dict or None: Match information if found, None otherwise
        """
        try:
            best_match = process.extractOne(image_name, excel_names, scorer=scorer)
            
            if best_match and best_match[1] >= min_score:
                return {
                    'excel_name': best_match[0],
                    'score': best_match[1]
                }
            return None
            
        except Exception:
            return None
    
    @staticmethod
    def get_all_matches(image_name, excel_names, scorer=fuzz.ratio, limit=5):
        """
        Get multiple potential matches for an image name
        
        Args:
            image_name (str): Name of image file (without extension)
            excel_names (list): List of names from Excel file
            scorer: Fuzzy matching scorer function
            limit (int): Maximum number of matches to return
            
        Returns:
            list: List of match tuples (name, score)
        """
        try:
            matches = process.extract(image_name, excel_names, scorer=scorer, limit=limit)
            return matches
        except Exception:
            return []