"""
Matching Module
Handles fuzzy string matching algorithms to match image files 
with Excel names using word-based scoring with perfect match priority.
"""

from tkinter import messagebox
from fuzzywuzzy import fuzz, process
from pathlib import Path
import re


class MatchingOperations:
    """Class containing all matching algorithm methods"""
    
    @staticmethod
    def split_name_into_words(name):
        """Split name into words by spaces, underscores, hyphens, and other separators"""
        # Remove special characters like parentheses but keep the content
        # Convert "Inès Benazzouz (Inoxtag)" -> "Inès Benazzouz Inoxtag"
        cleaned = re.sub(r'[()[\]{}]', ' ', name)
        
        # Split by spaces, underscores, hyphens, dots, and other separators
        words = re.split(r'[\s_\-\.]+', cleaned.lower().strip())
        
        # Filter out empty strings and very short words (less than 3 characters)
        words = [word for word in words if len(word) >= 3]
        
        return words
    
    @staticmethod
    def calculate_word_based_score(image_words, excel_words):
        """
        Calculate matching score based on word-by-word comparison
        Priority: Perfect matches > Partial matches > No matches
        Note: Only considers words with 3 or more characters
        """
        if not image_words or not excel_words:
            return 0
        
        perfect_matches = 0
        best_partial_scores = []
        
        # For each image word, find the best match in excel words
        for img_word in image_words:
            best_score = 0
            perfect_match_found = False
            
            for excel_word in excel_words:
                # Check for perfect match first
                if img_word == excel_word:
                    perfect_matches += 1
                    perfect_match_found = True
                    break
                
                # Check if one word contains the other (partial match)
                if img_word in excel_word or excel_word in img_word:
                    score = max(len(img_word), len(excel_word)) / max(len(img_word), len(excel_word)) * 100
                    best_score = max(best_score, score)
                else:
                    # Use fuzzy matching for similarity
                    score = fuzz.ratio(img_word, excel_word)
                    best_score = max(best_score, score)
            
            if not perfect_match_found and best_score > 0:
                best_partial_scores.append(best_score)
        
        # Calculate final score with heavy weight on perfect matches
        if perfect_matches > 0:
            # Perfect matches get very high base score
            base_score = 90 + (perfect_matches * 5)  # 90% + 5% per perfect match
            
            # Add bonus for partial matches
            if best_partial_scores:
                partial_bonus = sum(best_partial_scores) / len(best_partial_scores) * 0.1
                base_score = min(100, base_score + partial_bonus)
            
            return base_score
        else:
            # No perfect matches, rely on partial matches
            if best_partial_scores:
                # Average of best partial matches, but cap at 85% since no perfect matches
                avg_partial = sum(best_partial_scores) / len(best_partial_scores)
                return min(85, avg_partial)
            else:
                return 0
    
    @staticmethod
    def find_best_match_word_based(image_name, excel_names, excel_new_names=None):
        """
        Find the best match using word-based algorithm
        """
        image_words = MatchingOperations.split_name_into_words(image_name)
        best_match = None
        best_score = 0
        best_new_name = None
        
        print(f"Image words: {image_words}")
        
        for i, excel_name in enumerate(excel_names):
            if excel_name is None:  # Skip None entries
                continue
                
            excel_words = MatchingOperations.split_name_into_words(excel_name)
            score = MatchingOperations.calculate_word_based_score(image_words, excel_words)
            
            print(f"  '{excel_name}' -> words: {excel_words} -> score: {score:.1f}%")
            
            if score > best_score:
                best_score = score
                best_match = excel_name
                # Get corresponding new name if available
                if excel_new_names and i < len(excel_new_names):
                    best_new_name = excel_new_names[i]
                else:
                    best_new_name = None
        
        if best_match:
            return (best_match, best_score, best_new_name)
        return None
    
    @staticmethod
    def find_matches(app_instance):
        """Find matches between image files and Excel names using word-based algorithm"""
        if not app_instance.image_files:
            messagebox.showwarning("Warning", "Please select an image folder first")
            return
        
        if not app_instance.excel_names:
            messagebox.showwarning("Warning", "Please select an Excel file first")
            return
        
        app_instance.matches = []
        app_instance.unmatched_images = []  # Initialize unmatched images list
        min_score = app_instance.min_score_var.get()
        
        print(f"\n=== WORD-BASED MATCHING ALGORITHM ===")
        print(f"Minimum score threshold: {min_score}%")
        print(f"Total images: {len(app_instance.image_files)}")
        print(f"Total Excel names: {len(app_instance.excel_names)}")
        
        try:
            for image_file in app_instance.image_files:
                # Remove extension for matching
                image_name = Path(image_file).stem
                print(f"\nProcessing: '{image_name}'")
                
                # Find best match using word-based algorithm
                best_match = MatchingOperations.find_best_match_word_based(
                    image_name, 
                    app_instance.excel_names, 
                    getattr(app_instance, 'excel_new_names', None)
                )
                
                if best_match and best_match[1] >= min_score:
                    print(f"  ✅ MATCH: '{best_match[0]}' (Score: {best_match[1]:.1f}%)")
                    match_info = {
                        'image_file': image_file,
                        'excel_name': best_match[0],
                        'score': round(best_match[1], 1),
                        'action': 'Copy'
                    }
                    # Add new name if available
                    if len(best_match) > 2 and best_match[2]:
                        match_info['new_name'] = best_match[2]
                    else:
                        match_info['new_name'] = None
                    
                    app_instance.matches.append(match_info)
                else:
                    # Add to unmatched images
                    unmatched_info = {
                        'image_file': image_file,
                        'best_candidate': best_match[0] if best_match else 'No candidate found',
                        'score': round(best_match[1], 1) if best_match else 0,
                        'reason': f"Score {best_match[1]:.1f}% below threshold {min_score}%" if best_match else "No suitable candidate found"
                    }
                    app_instance.unmatched_images.append(unmatched_info)
                    
                    if best_match:
                        print(f"  ❌ REJECTED: '{best_match[0]}' (Score: {best_match[1]:.1f}% < {min_score}%)")
                    else:
                        print(f"  ❌ NO MATCH FOUND")
            
            # Update matches tree - will be called from main app
            # Note: UI update is handled by the calling method to avoid circular imports
            
            # Sort matches: non-perfect scores (< 100%) first, then perfect scores
            app_instance.matches.sort(key=lambda x: (x['score'] == 100.0, x['score']))
            
            print(f"\n=== MATCHING COMPLETE ===")
            print(f"Found {len(app_instance.matches)} matches above {min_score}% similarity")
            print(f"Found {len(app_instance.unmatched_images)} unmatched images")
            print("Matches sorted: non-perfect scores first")
            
            messagebox.showinfo("Matches Found", 
                f"Found {len(app_instance.matches)} matches and {len(app_instance.unmatched_images)} unmatched images\n" +
                f"Threshold: {min_score}% similarity using word-based algorithm\n" +
                "Non-perfect matches shown first for review")
            
        except Exception as e:
            messagebox.showerror("Error", f"Error finding matches: {str(e)}")
    
    @staticmethod
    def get_custom_match(image_name, excel_names, excel_new_names=None, scorer=fuzz.ratio, min_score=70):
        """
        Get custom match with specified parameters (legacy method for compatibility)
        Now uses word-based algorithm by default
        """
        try:
            best_match = MatchingOperations.find_best_match_word_based(image_name, excel_names, excel_new_names)
            
            if best_match and best_match[1] >= min_score:
                result = {
                    'excel_name': best_match[0],
                    'score': best_match[1]
                }
                if len(best_match) > 2 and best_match[2]:
                    result['new_name'] = best_match[2]
                return result
            return None
            
        except Exception:
            return None
    
    @staticmethod
    def get_all_matches(image_name, excel_names, scorer=fuzz.ratio, limit=5):
        """
        Get multiple potential matches for an image name using word-based algorithm
        """
        try:
            image_words = MatchingOperations.split_name_into_words(image_name)
            matches = []
            
            for excel_name in excel_names:
                excel_words = MatchingOperations.split_name_into_words(excel_name)
                score = MatchingOperations.calculate_word_based_score(image_words, excel_words)
                matches.append((excel_name, score))
            
            # Sort by score (highest first) and return top matches
            matches.sort(key=lambda x: x[1], reverse=True)
            return matches[:limit]
            
        except Exception:
            return []