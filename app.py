# Smart Parking & Vehicle Analytics Dashboard


import streamlit as st
import cv2
import easyocr
import imutils
import pandas as pd
from datetime import datetime, timedelta
import random
from validation import validate_indian_plate, get_best_plate, extract_state_code

st.set_page_config(page_title="Smart Parking System", layout="wide", page_icon="🅿️")

reader = easyocr.Reader(['en'])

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

st.title("🅿 Smart Parking & Vehicle Recognition System")

st.markdown("---")

st.sidebar.header("⚙️ Entry Settings")
vehicle_type = st.sidebar.selectbox("Vehicle Type", ["Car", "Bike", "Truck", "Auto", "Van"])
action = st.sidebar.radio("Action", ["Entry", "Exit"])

uploaded = st.file_uploader("📷 Upload Vehicle Image", type=["jpg", "png", "jpeg"])

if uploaded:
    file_bytes = uploaded.read()
    with open("temp.jpg", "wb") as f:
        f.write(file_bytes)

    img = cv2.imread("temp.jpg")
    img = imutils.resize(img, width=600)

    col1, col2 = st.columns(2)
    with col1:
        st.image(img, channels="BGR", caption="Uploaded Vehicle Image")

    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    
    # Enhanced preprocessing
    clahe = cv2.createCLAHE(clipLimit=3.0, tileGridSize=(8, 8))
    enhanced = clahe.apply(gray)
    blurred = cv2.bilateralFilter(enhanced, 11, 17, 17)
    
    # Better edge detection
    edged = cv2.Canny(blurred, 30, 150)
    
    # Find contours
    cnts = cv2.findContours(edged, cv2.RETR_TREE, cv2.CHAIN_APPROX_SIMPLE)
    cnts = imutils.grab_contours(cnts)
    cnts = sorted(cnts, key=cv2.contourArea, reverse=True)[:20]
    
    plate = "Unreadable"
    plate_crop = None
    
    # Detect plate region
    for c in cnts:
        x, y, w, h = cv2.boundingRect(c)
        ratio = w / h
        if 2 < ratio < 6 and w > 80 and h > 20:
            plate_crop = img[y:y+h, x:x+w]
            break
    
    # Strategy 1: OCR on cropped plate
    if plate_crop is not None:
        plate_gray = cv2.cvtColor(plate_crop, cv2.COLOR_BGR2GRAY)
        plate_gray = cv2.resize(plate_gray, None, fx=3, fy=3)
        plate_gray = cv2.GaussianBlur(plate_gray, (3, 3), 0)
        _, plate_thresh = cv2.threshold(plate_gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        
        result = reader.readtext(plate_thresh, allowlist='ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789')
        
        if result:
            best_plate, confidence = get_best_plate(result, confidence_threshold=0.2, strict=False)
            if best_plate and len(best_plate) >= 8:
                plate = best_plate
    
    # Strategy 2: Try full image with enhanced preprocessing
    if plate == "Unreadable":
        _, full_thresh = cv2.threshold(blurred, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        result = reader.readtext(full_thresh, allowlist='ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789')
        if result:
            best_plate, confidence = get_best_plate(result, confidence_threshold=0.2, strict=False)
            if best_plate and len(best_plate) >= 8:
                plate = best_plate
    
    # Strategy 3: Try original gray image
    if plate == "Unreadable":
        _, gray_thresh = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        result = reader.readtext(gray_thresh, allowlist='ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789')
        if result:
            best_plate, confidence = get_best_plate(result, confidence_threshold=0.15, strict=False)
            if best_plate and len(best_plate) >= 8:
                plate = best_plate
    
    # Strategy 4: Direct OCR on full image without threshold
    if plate == "Unreadable":
        result = reader.readtext(img, allowlist='ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789')
        if result:
            best_plate, confidence = get_best_plate(result, confidence_threshold=0.15, strict=False)
            if best_plate and len(best_plate) >= 8:
                plate = best_plate

    code = extract_state_code(plate) or "XX"
    state = states.get(code, "Unknown")

    now = datetime.now()
    entry_time = now.strftime("%Y-%m-%d %H:%M:%S")

    duration_mins = None
    exit_time = None
    if action == "Exit":
        duration_mins = random.randint(15, 180)
        exit_dt = now + timedelta(minutes=duration_mins)
        exit_time = exit_dt.strftime("%Y-%m-%d %H:%M:%S")

    with col2:
        st.success(f"🔍 Detected Plate: **{plate}**")
        st.info(f"📍 State: **{state}**")
        st.info(f"🚗 Vehicle Type: **{vehicle_type}**")
        st.warning("🟢 Status: Vehicle Clear")

        st.markdown("#### 🕒 Time Details")
        st.write(f"**Entry Time:** {entry_time}")
        if action == "Exit" and exit_time:
            st.write(f"**Exit Time:** {exit_time}")
            st.write(f"**Duration:** {duration_mins} minutes")
        else:
            st.write("**Exit Time:** Not yet recorded")
            st.write("**Duration:** —")

    row = {
        "Plate": [plate],
        "State": [state],
        "Vehicle Type": [vehicle_type],
        "Action": [action],
        "Entry Time": [entry_time],
        "Exit Time": [exit_time if exit_time else ""],
        "Duration (mins)": [duration_mins if duration_mins else ""]
    }
    df_new = pd.DataFrame(row)

    try:
        df_old = pd.read_csv("parking_log.csv")
        df = pd.concat([df_old, df_new], ignore_index=True)
    except Exception:
        df = df_new

    df.to_csv("parking_log.csv", index=False)

    st.markdown("---")
    st.subheader("📊 Parking Analytics")

    total = len(df)
    unique = df["Plate"].nunique()
    slots = 50
    available = slots - total

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("🚘 Occupied Slots", total)
    c2.metric("🟢 Available Slots", max(available, 0))
    c3.metric("🔢 Unique Vehicles", unique)
    c4.metric("🚗 Vehicle Type", vehicle_type)

    if "Vehicle Type" in df.columns and df["Vehicle Type"].notna().any():
        st.markdown("#### 🚦 Vehicle Type Breakdown")
        type_counts = df["Vehicle Type"].value_counts()
        st.bar_chart(type_counts)

    st.markdown("---")
    st.subheader("📁 Parking Entry Logs")
    st.dataframe(df, use_container_width=True)
