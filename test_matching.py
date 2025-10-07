"""
Test the new word-based matching algorithm
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from methods.matching import MatchingOperations

def test_word_based_matching():
    print("=== TESTING WORD-BASED MATCHING ALGORITHM ===\n")
    
    # Test cases based on your examples
    test_cases = [
        {
            'image': 'inox.jpg',
            'excel_names': ['Inès Benazzouz (Inoxtag)', 'John Doe', 'Jane Smith'],
            'expected_match': 'Inès Benazzouz (Inoxtag)'
        },
        {
            'image': 'john_doe_photo.jpg',
            'excel_names': ['John Doe', 'Jane Smith', 'Robert Johnson'],
            'expected_match': 'John Doe'
        },
        {
            'image': 'jane-smith-pic.png',
            'excel_names': ['John Doe', 'Jane Smith', 'Robert Johnson'],
            'expected_match': 'Jane Smith'
        },
        {
            'image': 'bob_johnson_headshot.jpg',
            'excel_names': ['John Doe', 'Jane Smith', 'Robert Johnson'],
            'expected_match': 'Robert Johnson'
        }
    ]
    
    for i, test in enumerate(test_cases, 1):
        print(f"TEST {i}: {test['image']}")
        print("-" * 50)
        
        # Remove extension
        image_name = test['image'].replace('.jpg', '').replace('.png', '')
        
        # Find best match
        result = MatchingOperations.find_best_match_word_based(image_name, test['excel_names'])
        
        if result:
            match_name, score = result
            print(f"Best Match: '{match_name}' (Score: {score:.1f}%)")
            
            if match_name == test['expected_match']:
                print("✅ CORRECT MATCH!")
            else:
                print(f"❌ Expected: '{test['expected_match']}'")
        else:
            print("❌ NO MATCH FOUND")
        
        print("\n")

if __name__ == "__main__":
    test_word_based_matching()