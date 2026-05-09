# Face Recognition System

A complete Face Recognition System with a FastAPI backend and MongoDB logging. 

A real-time face recognition and attendance management system using AdaFace embeddings and ArcFace (Buffalo Large) for highly accurate face detection and identification. Implemented FAISS-based vector similarity search for fast and efficient face matching across large datasets. Built a mask-aware recognition pipeline by fine-tuning MobileNetV2, enabling reliable identification even when faces are partially covered. Designed an automated attendance logging system integrated with MongoDB to store recognized user data with timestamps. Integrated CCTV and live video stream support for continuous monitoring and real-time attendance tracking.


## Project Structure

```bash
face_recognition/
├── app/                    # FastAPI backend application
├── dataset/                # Folder storing images for recognition
├── recorded_clips/         # Folder for testing videos
├── captured_images/        # Saved frame captures
├── detection.py            # Main OpenCV detection script
├── main.py                 # Main script for FastAPI
├── mask_detector_strong.h5 # Pre-trained mask model
├── requirements.txt        # Python dependencies
└── README.md               # Project documentation
```

## Models and Methods Used

- **Face Detection**: [InsightFace](https://github.com/deepinsight/insightface) 

- **Mask Detection**: Custom Keras Deep Learning Model (MobileNetV2)

- **Similarity Search**: [FAISS](https://github.com/facebookresearch/faiss) for fast matching

- **Database Logs**: MongoDB (for detections and logging)


##  Available API Endpoints

Once the FastAPI server is running (`Terminal 1`), you can interact with these endpoints (or view them interactively at `http://127.0.0.1:8000/docs`):

### Member Management

- **`POST /members/create`** - Create a new member by uploading their photo and name. (Required for the dataset).

- **`GET /members`** - Get a list of all registered members known to the system.

- **`DELETE /members/{name}`** - Delete a member and all their photos from the dataset.



### Face & Mask Detections

- **`POST /detections/detect`** - Record a new face/mask detection event (Used automatically by `detection.py`).

- **`GET /detections/present`** - Get a dynamic list of all unique persons currently detected by the cameras.

---



##  Easy Setup Guide

### 1. Create a Virtual Environment
```bash
python -m venv venv

# For Windows
venv\Scripts\activate

# For Linux/macOS
source venv/bin/activate
```

### 2. Install Requirements
```bash
pip install -r requirements.txt
```

### 3. Setup MongoDB (Database)
This project requires MongoDB to log the face recognitions. 

1. Download and install [MongoDB Community Server](https://www.mongodb.com/try/download/community) for your operating system.

2. Once installed, ensure the MongoDB service is running locally on your machine on port `27017` (the default).
3. The project comes with a `.env` file configured automatically for your local database:
   ```env
   MONGODB_URI=mongodb://localhost:27017
   DATABASE_NAME=argus
   ```

---

##  How to Run the System

You will need **two separate terminals** running at the same time. Open both and make sure the virtual environment is active in both (`venv\Scripts\activate`).

### Terminal 1: Start the API Database Server
Run the FastAPI backend using `uvicorn`:
```bash
uvicorn app.app:app --reload
```

> **Note:** Once the API server is running, you can view and test all the endpoints by visiting **[http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)**!

### Terminal 2: Start the Detection Script
Before running, you can choose what to detect from inside `detection.py` (Line 23 & 24):

- **Option 1**: Recorded Clip (`VIDEO_SOURCE = "recorded_clips/clip_20260302_120833.avi"`)

- **Option 2**: Live CCTV (`VIDEO_SOURCE = "rtsp://user:User@123@103.78.221.146.../101/"`)

Once you chose your source, run the script:
```bash
python detection.py
```

###  Controls
While the detection is running:
- Press `q` to quit safely
- Press `c` to capture a screenshot (saved to `captured_images/`)
