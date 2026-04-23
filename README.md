#  Smart Vehicle Monitoring System

##  Overview

The **Smart Vehicle Monitoring System** is an AI-based application designed to detect and recognize vehicle license plates from images. It uses computer vision techniques along with Optical Character Recognition (OCR) to extract text from number plates and maintain a structured log of vehicle entries.

---

##  Objectives

* Detect license plates from vehicle images
* Extract text using OCR
* Identify vehicle registration state
* Store and manage vehicle entry data
* Provide a simple and interactive dashboard

---

## Technologies Used

* **Python**
* **OpenCV** – Image processing
* **EasyOCR** – Text extraction
* **Streamlit** – Web interface
* **Pandas** – Data handling

---

##  System Workflow

1. User uploads a vehicle image
2. Image is processed using OpenCV
3. Number plate region is detected
4. OCR extracts the plate number
5. Data is stored in a CSV file
6. Results are displayed on the dashboard

---

##  Features

* 📸 License plate detection from images
* 🔤 Automatic text extraction (OCR)
* 🧾 Vehicle entry logging system
* 🔍 Search vehicle by plate number
* 🚨 Duplicate vehicle detection
* 📊 Basic analytics dashboard
* 📥 Download vehicle logs as CSV
* 🚗 Vehicle type classification (manual selection)

---

##  Project Structure

```
├── app.py                # Streamlit UI
├── main.py              # Core processing logic
├── vehicle_log.csv      # Stored vehicle data
├── modules/             # Image processing scripts
├── requirements.txt     # Dependencies
```

---

## ▶ How to Run the Project

### 1. Clone or Extract Project

```
unzip project.zip
cd project-folder
```

### 2. Create Virtual Environment

```
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies

```
pip install -r requirements.txt
```

### 4. Run Application

```
streamlit run app.py
```

### 5. Open in Browser

```
http://localhost:8501
```

---

## 📊 Output

* Detected license plate number
* Vehicle state information
* Entry timestamp
* Updated vehicle log table

---

## 🚀 Future Enhancements

* Real-time video-based detection
* Integration with database (MongoDB/MySQL)
* Automatic vehicle type classification
* Owner identification system
* Alert system for suspicious or stolen vehicles

---





