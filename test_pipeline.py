#!/usr/bin/env python3
# Test validation pipeline
# Usage: python test_pipeline.py

from validation import validate_indian_plate, get_best_plate, extract_state_code, is_valid_plate_length

print("=" * 60)
print("VALIDATION PIPELINE TEST")
print("=" * 60)

# Test 1: Plate format validation
print("\n[TEST 1] Indian Plate Format Validation")
print("-" * 60)
test_plates = [
    ("MH 20 EE 7602", True),   # With spaces - should work
    ("MH20EE7602", True),       # Without spaces - should work
    ("DL01AB1234", True),       # Valid format
    ("XX12XX1234", True),       # Valid format pattern
    ("INVALID", False),         # Invalid
    ("MH20EE7", False),         # Too short
    ("MH20EE70623", False),     # Invalid format (5 digits)
]

for plate, expected in test_plates:
    is_valid, clean = validate_indian_plate(plate)
    status = "✅ PASS" if is_valid == expected else "❌ FAIL"
    print(f"{status} | {plate:20} -> Valid: {is_valid:5} | Clean: {str(clean):15}")

# Test 2: State code extraction
print("\n[TEST 2] State Code Extraction")
print("-" * 60)
test_plates_state = [
    ("MH20EE7602", "MH"),
    ("DL01AB1234", "DL"),
    ("KA09XX0001", "KA"),
    ("INVALID", None),
]

for plate, expected_code in test_plates_state:
    if validate_indian_plate(plate)[0]:
        code = extract_state_code(plate)
        status = "✅ PASS" if code == expected_code else "❌ FAIL"
        print(f"{status} | Plate: {plate:15} -> State Code: {code}")
    else:
        print(f"⏭️  SKIP | {plate:15} (Invalid plate)")

# Test 3: Simulate OCR results
print("\n[TEST 3] OCR Result Filtering (Simulated)")
print("-" * 60)

# Simulate OCR output: [text, chars, confidence]
simulated_ocr = [
    ([[], "GARBAGE", 0.15]),  # Low confidence, invalid format
    ([[], "MH20EE", 0.25]),   # Valid format but short
    ([[], "MH20EE7602", 0.88]),  # Valid plate, high confidence
    ([[], "DL01AB1234", 0.92]), # Valid plate, very high confidence
    ([[], "RANDOM123456", 0.45]), # Invalid format despite decent confidence
]

print(f"Simulated OCR Results: {len(simulated_ocr)} results found")
best_plate, confidence = get_best_plate(simulated_ocr, confidence_threshold=0.25)

if best_plate:
    print(f"✅ Best Plate Found: {best_plate} (Confidence: {confidence:.2f})")
else:
    print("❌ No valid plate found")

# Test 4: Edge cases
print("\n[TEST 4] Edge Cases")
print("-" * 60)

edge_cases = [
    ("  MH20EE7602  ", True),  # With leading/trailing spaces
    ("mh20ee7602", True),       # Lowercase
    ("MH 20 EE 7602", True),    # With internal spaces
    ("MH-20-EE-7602", False),   # With hyphens
    ("", False),                # Empty string
]

for plate, expected in edge_cases:
    is_valid, clean = validate_indian_plate(plate)
    status = "✅ PASS" if is_valid == expected else "❌ FAIL"
    print(f"{status} | {plate:25} -> Valid: {is_valid:5}")

print("\n" + "=" * 60)
print("TEST COMPLETE")
print("=" * 60)
