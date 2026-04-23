# Offline Number Plate Recognition Pipeline

# Course : Computer Vision

import cv2
import imutils
import easyocr
import numpy as np
import csv
from datetime import datetime, timedelta
import random
from validation import validate_indian_plate, get_best_plate, extract_state_code

reader = easyocr.Reader(['en'])

# Full Indian state code mapping
states = {
    "AN": "Andaman & Nicobar", "AP": "Andhra Pradesh", "AR": "Arunachal Pradesh",
    "AS": "Assam", "BR": "Bihar", "CG": "Chhattisgarh", "CH": "Chandigarh",
    "DD": "Daman & Diu", "DL": "Delhi", "DN": "Dadra & Nagar Haveli",
    "GA": "Goa", "GJ": "Gujarat", "HP": "Himachal Pradesh", "HR": "Haryana",
    "JH": "Jharkhand", "JK": "Jammu & Kashmir", "KA": "Karnataka",
    "KL": "Kerala", "LA": "Ladakh", "LD": "Lakshadweep", "MH": "Maharashtra",
    "ML": "Meghalaya", "MN": "Manipur", "MP": "Madhya Pradesh", "MZ": "Mizoram",
    "NL": "Nagaland", "OD": "Odisha", "PB": "Punjab", "PY": "Puducherry",
    "RJ": "Rajasthan", "SK": "Sikkim", "TN": "Tamil Nadu", "TR": "Tripura",
    "TS": "Telangana", "UK": "Uttarakhand", "UP": "Uttar Pradesh", "WB": "West Bengal"
}

stolen_list = ["DL1CAB1234", "MH14AB1234", "PB07XX9999", "KA09ZZ0001"]

vehicle_types = ["Car", "Bike", "Truck", "Auto", "Van"]

img_path = "dataset/State-wise_OLX/DL/DL1.jpg"
state_code = img_path.split("/")[-2]

img = cv2.imread(img_path)
img = imutils.resize(img, width=600)

gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

# Enhanced preprocessing with CLAHE for better contrast
clahe = cv2.createCLAHE(clipLimit=3.0, tileGridSize=(8, 8))
enhanced = clahe.apply(gray)
blurred = cv2.bilateralFilter(enhanced, 11, 17, 17)

# Better Canny parameters
edged = cv2.Canny(blurred, 30, 150)

cnts = cv2.findContours(edged, cv2.RETR_TREE, cv2.CHAIN_APPROX_SIMPLE)
cnts = imutils.grab_contours(cnts)
cnts = sorted(cnts, key=cv2.contourArea, reverse=True)[:20]

plate_crop = None
detected_text = "Unreadable"
ocr_result = []

# Improved contour filtering
for c in cnts:
    x, y, w, h = cv2.boundingRect(c)
    ratio = w / h
    if 2 < ratio < 6 and w > 80 and h > 20:
        plate_crop = img[y:y+h, x:x+w]
        cv2.rectangle(img, (x, y), (x+w, y+h), (0, 255, 0), 2)
        break

cv2.imwrite("outputs/detected_plate.jpg", img)

if plate_crop is not None:
    plate_gray = cv2.cvtColor(plate_crop, cv2.COLOR_BGR2GRAY)
    plate_gray = cv2.resize(plate_gray, None, fx=3, fy=3)
    plate_gray = cv2.GaussianBlur(plate_gray, (3, 3), 0)
    _, plate_thresh = cv2.threshold(plate_gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    cv2.imwrite("outputs/cropped_plate.jpg", plate_thresh)
    ocr_result = reader.readtext(plate_thresh, allowlist='ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789')

# Use validation to get best result
if ocr_result:
    best_plate, confidence = get_best_plate(ocr_result, confidence_threshold=0.2, strict=False)
    if best_plate and len(best_plate) >= 8:
        detected_text = best_plate
else:
    # Strategy 2: Try full image with enhanced preprocessing
    _, full_thresh = cv2.threshold(blurred, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    fallback = reader.readtext(full_thresh, allowlist='ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789')
    if fallback:
        best_plate, confidence = get_best_plate(fallback, confidence_threshold=0.2, strict=False)
        if best_plate and len(best_plate) >= 8:
            detected_text = best_plate

# Strategy 3: Try original gray image
if detected_text == "Unreadable":
    _, gray_thresh = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    fallback = reader.readtext(gray_thresh, allowlist='ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789')
    if fallback:
        best_plate, confidence = get_best_plate(fallback, confidence_threshold=0.15, strict=False)
        if best_plate and len(best_plate) >= 8:
            detected_text = best_plate

# Strategy 4: Direct OCR on full image without threshold
if detected_text == "Unreadable":
    fallback = reader.readtext(img, allowlist='ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789')
    if fallback:
        best_plate, confidence = get_best_plate(fallback, confidence_threshold=0.15, strict=False)
        if best_plate and len(best_plate) >= 8:
            detected_text = best_plate

print("Detected Plate  :", detected_text)
print("State Code      :", state_code)
print("Detected State  :", states.get(state_code, "Unknown"))

# Stolen check
if detected_text in stolen_list:
    print("⚠️  STOLEN VEHICLE ALERT")
else:
    print("✅  Vehicle Clear")

# Duplicate check
duplicate = False
try:
    with open("parking_log.csv", "r") as f:
        if detected_text in f.read():
            duplicate = True
except Exception:
    pass

print("Duplicate Entry :", "Yes" % duplicate if duplicate else "No")

# Timestamp + duration
vehicle_type = random.choice(vehicle_types)
entry_time = datetime.now()
duration_mins = random.randint(10, 240)
exit_time = entry_time + timedelta(minutes=duration_mins)

entry_str = entry_time.strftime("%Y-%m-%d %H:%M:%S")
exit_str  = exit_time.strftime("%Y-%m-%d %H:%M:%S")

print(f"Entry Time      : {entry_str}")
print(f"Exit Time       : {exit_str}")
print(f"Duration        : {duration_mins} minutes")
print(f"Vehicle Type    : {vehicle_type}")

# Log to CSV
with open("parking_log.csv", "a", newline="") as f:
    writer = csv.writer(f)
    writer.writerow([detected_text, state_code, states.get(state_code, "Unknown"),
                     vehicle_type, entry_str, exit_str, duration_mins])

print("Log Saved ✅")

# Parking stats
try:
    with open("parking_log.csv", "r") as f:
        lines = f.readlines()
        total = len(lines)
        unique = len(set(l.split(",")[0].strip() for l in lines))
except Exception:
    total, unique = 0, 0

slots = 50
print(f"Occupied Slots  : {total}")
print(f"Available Slots : {max(slots - total, 0)}")
print(f"Unique Vehicles : {unique}")
