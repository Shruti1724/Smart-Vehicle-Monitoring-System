# Validation utilities for number plate detection
# Author : Shruti Jaggi | Roll No : 123B1C045

import re

def validate_indian_plate(plate_text):
    """
    Validate Indian number plate format
    Standard format: STATE_CODE (2 letters) + DISTRICT_CODE (2 digits) + LETTERS (2 letters) + DIGITS (4 digits)
    Example: MH20EE7602, DL01AB1234
    """
    # Remove spaces and convert to uppercase
    plate_clean = plate_text.replace(" ", "").upper()
    
    # Pattern: 2 letters + 2 digits + 2 letters + 4 digits
    pattern = r'^[A-Z]{2}\d{2}[A-Z]{2}\d{4}$'
    
    if re.match(pattern, plate_clean):
        return True, plate_clean
    
    return False, None

def extract_state_code(plate_text):
    """Extract the state code from a valid plate"""
    plate_clean = plate_text.replace(" ", "").upper()
    
    # First 2 characters are state code
    if len(plate_clean) >= 2:
        return plate_clean[:2]
    
    return None

def is_valid_plate_length(text):
    """Check if text has minimum characters for a plate (at least 8 chars)"""
    clean = text.replace(" ", "").upper()
    return len(clean) >= 8 and len(clean) <= 12

def filter_ocr_results(ocr_results, confidence_threshold=0.3):
    """Filter OCR results by confidence and validity"""
    valid_results = []
    
    for result in ocr_results:
        text = result[1]
        confidence = result[2]
        
        # Check confidence
        if confidence < confidence_threshold:
            continue
        
        # Check length
        if not is_valid_plate_length(text):
            continue
        
        # Check format
        is_valid, clean_plate = validate_indian_plate(text)
        if is_valid:
            valid_results.append({
                'text': clean_plate,
                'confidence': confidence,
                'original': text
            })
    
    return valid_results

def get_best_plate(ocr_results, confidence_threshold=0.3, strict=False):
    """Get the best quality plate from OCR results"""
    valid = filter_ocr_results(ocr_results, confidence_threshold)
    
    if valid:
        # Sort by confidence descending
        best = sorted(valid, key=lambda x: x['confidence'], reverse=True)[0]
        return best['text'], best['confidence']
    
    # If no valid plates found and not strict mode, return best by confidence alone
    if not strict and ocr_results:
        best_result = max(ocr_results, key=lambda x: x[2])
        text = best_result[1].replace(" ", "").upper()
        if len(text) >= 8:  # At least valid plate length
            return text, best_result[2]
    
    return None, 0.0

if __name__ == "__main__":
    # Test cases
    test_plates = [
        "MH 20 EE 7602",
        "DL01AB1234",
        "MH20EE7602",
        "XX12XX1234",
        "INVALID",
        "MH20EE7",
        "MH20E7602"
    ]
    
    for plate in test_plates:
        is_valid, clean = validate_indian_plate(plate)
        print(f"{plate:20} -> Valid: {is_valid:5} | Clean: {clean}")
