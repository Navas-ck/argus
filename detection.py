"""
Argus Detection Module
Integrates face detection with MongoDB storage via FastAPI API
"""

import cv2
import numpy as np
import os
import time
import threading
import queue
import requests
from datetime import datetime
from tensorflow.keras.models import load_model
from insightface.app import FaceAnalysis
import faiss
from app.utils.video_stream import update_frame

MASK_MODEL_PATH = "mask_detector_strong.h5"
DATASET_PATH = "dataset"

VIDEO_SOURCE = "recorded_clips/WhatsApp Video 2026-03-09 at 7.25.03 PM.mp4"
#VIDEO_SOURCE = "rtsp://user:User@123@103.78.221.146:554/Streaming/Channels/101/"

SAVE_DIR = "captured_images"
os.makedirs(SAVE_DIR, exist_ok=True)

class_names = ["without_mask", "with_mask"]

EMBED_THRESHOLD_MASKED = 0.30
EMBED_THRESHOLD_UNMASKED = 0.45
EMBED_DIM = 512

FRAME_SKIP = 1
RESIZE_W = 640
RESIZE_H = 480
MIN_MASK_CONF = 0.60
QUEUE_SIZE = 1

API_URL = "http://127.0.0.1:8000"
DETECTION_ENDPOINT = f"{API_URL}/detections/detect"
CAMERA_LOCATION = "CCTV Camera 1"  # Customize as needed

print("[INFO] Loading mask model...")
mask_model = load_model(MASK_MODEL_PATH)
height, width = 224, 224

print("[INFO] Loading InsightFace...")
app = FaceAnalysis(name="buffalo_l")
app.prepare(ctx_id=0)

def normalize_embedding(emb):
    emb = np.array(emb, dtype=np.float32)
    norm = np.linalg.norm(emb)
    return emb if norm == 0 else emb / norm


def load_dataset_embeddings(dataset_path):
    index = faiss.IndexFlatIP(EMBED_DIM)
    labels = []
    count = 0

    if not os.path.exists(dataset_path):
        print("[WARNING] Dataset not found.")
        return index, labels

    for person_name in sorted(os.listdir(dataset_path)):
        person_dir = os.path.join(dataset_path, person_name)
        if not os.path.isdir(person_dir):
            continue

        for img_file in os.listdir(person_dir):
            img_path = os.path.join(person_dir, img_file)
            img = cv2.imread(img_path)
            if img is None:
                continue

            faces = app.get(img)
            if len(faces) == 0:
                continue

            emb = normalize_embedding(faces[0].embedding)
            index.add(np.expand_dims(emb, axis=0))
            labels.append(person_name)
            count += 1

    print(f"[INFO] Loaded {count} embeddings from {len(set(labels))} people.")
    return index, labels


def match_face(embedding, index, labels, threshold):
    if index.ntotal == 0:
        return None, 0.0

    emb = normalize_embedding(embedding)
    distances, indices = index.search(np.expand_dims(emb, axis=0), 1)
    sim = float(distances[0][0])

    if sim >= threshold:
        return labels[int(indices[0][0])], sim
    return None, sim

def store_detection_to_mongodb(person_name, confidence, mask_status, location):
    """
    Store detection record to MongoDB via FastAPI API
    
    Args:
        person_name: Detected person's name
        confidence: Detection confidence score
        mask_status: Mask status ("with_mask" or "without_mask")
        location: Camera/location name
    """
    try:
        # Prepare detection data
        detection_data = {
            "name": person_name,
            "confidence": float(confidence),
            "timestamp": datetime.utcnow().isoformat(),
            "location": location
        }
        
        # Send to API
        response = requests.post(DETECTION_ENDPOINT, data=detection_data, timeout=5)
        
        if response.status_code == 201:
            result = response.json()
            print(f"[MONGODB] ✓ Detection stored: {person_name} ({confidence:.2f}) - ID: {result['detection_id']}")
            return True
        else:
            print(f"[MONGODB] ✗ Error storing detection: {response.status_code} - {response.text}")
            return False
    
    except requests.exceptions.ConnectionError:
        print(f"[MONGODB] ✗ Cannot connect to API at {API_URL}")
        return False
    except Exception as e:
        print(f"[MONGODB] ✗ Error: {e}")
        return False


frame_queue = queue.Queue(maxsize=QUEUE_SIZE)
stop_event = threading.Event()


def frame_reader():
    while not stop_event.is_set():

        cap = cv2.VideoCapture(VIDEO_SOURCE, cv2.CAP_FFMPEG)

        if VIDEO_SOURCE.lower().startswith("rtsp"):
            cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)

        if not cap.isOpened():
            print("[WARNING] Cannot open source. Retrying...")
            time.sleep(2)
            continue

        print("[INFO] Source connected.")

        # ✅ Get FPS for recorded video
        video_fps = cap.get(cv2.CAP_PROP_FPS)

        if VIDEO_SOURCE.lower().startswith("rtsp") or video_fps <= 0:
            video_fps = None
        else:
            frame_delay = 1.0 / video_fps
            print(f"[INFO] Recorded video FPS: {video_fps}")

        while not stop_event.is_set():
            start_read = time.time()

            ret, frame = cap.read()

            if not ret:
                print("[INFO] Video ended or frame lost.")
                break

            if not frame_queue.empty():
                try:
                    frame_queue.get_nowait()
                except queue.Empty:
                    pass

            frame_queue.put(frame)

            # ✅ Control speed ONLY for recorded video
            if video_fps is not None:
                elapsed = time.time() - start_read
                if elapsed < frame_delay:
                    time.sleep(frame_delay - elapsed)

        cap.release()


threading.Thread(target=frame_reader, daemon=True).start()

print("[INFO] Starting face detection and MongoDB logging...")
print(f"[INFO] API URL: {API_URL}")
print(f"[INFO] Camera Location: {CAMERA_LOCATION}")
frame_count = 0
last_detection_time = {}
best_confidence_score = {}
DETECTION_COOLDOWN = 30
print("[INFO] Loading dataset embeddings...")
faiss_index, faiss_labels = load_dataset_embeddings(DATASET_PATH)
print(f"[INFO] FAISS index ready with {faiss_index.ntotal} embeddings")

while True:

    if frame_queue.empty():
        continue

    frame = frame_queue.get()
    frame_count += 1

    if frame_count % FRAME_SKIP != 0:
        continue

    start_time = time.time()

    frame_resized = cv2.resize(frame, (RESIZE_W, RESIZE_H))
    scale_x = frame.shape[1] / RESIZE_W
    scale_y = frame.shape[0] / RESIZE_H

    faces = app.get(frame_resized)
    current_frame_detections = []

    for face in faces:
        x1, y1, x2, y2 = face.bbox.astype(int)

        x1 = int(x1 * scale_x)
        y1 = int(y1 * scale_y)
        x2 = int(x2 * scale_x)
        y2 = int(y2 * scale_y)

        x1 = max(0, x1)
        y1 = max(0, y1)
        x2 = min(frame.shape[1], x2)
        y2 = min(frame.shape[0], y2)

        face_crop = frame[y1:y2, x1:x2]
        if face_crop.size == 0:
            continue

        face_rgb = cv2.cvtColor(face_crop, cv2.COLOR_BGR2RGB)
        face_resized_mask = cv2.resize(face_rgb, (width, height))
        face_input = face_resized_mask.astype("float32") / 255.0
        face_input = np.expand_dims(face_input, axis=0)

        pred = mask_model.predict(face_input, verbose=0)[0]

        if len(pred) == 2:
            without_mask_prob = float(pred[0])
            with_mask_prob = float(pred[1])
        else:
            without_mask_prob = float(pred[0])
            with_mask_prob = 1 - without_mask_prob

        if with_mask_prob > without_mask_prob:
            class_index = 1
            confidence = with_mask_prob
            mask_status = "with_mask"
        else:
            class_index = 0
            confidence = without_mask_prob
            mask_status = "without_mask"

        if confidence < MIN_MASK_CONF:
            continue

        threshold = EMBED_THRESHOLD_MASKED if class_index == 1 else EMBED_THRESHOLD_UNMASKED

        person_name, sim_score = match_face(
            face.embedding,
            faiss_index,
            faiss_labels,
            threshold
        )

        if person_name:
            if person_name not in current_frame_detections:
                current_frame_detections.append(person_name)
            
            current_time = time.time()
            last_time = last_detection_time.get(person_name, 0)
            
            if person_name not in best_confidence_score:
                best_confidence_score[person_name] = sim_score
            else:
                best_confidence_score[person_name] = max(best_confidence_score[person_name], sim_score)
            
            if current_time - last_time > DETECTION_COOLDOWN:
                store_detection_to_mongodb(
                    person_name=person_name,
                    confidence=best_confidence_score[person_name],
                    mask_status=mask_status,
                    location=CAMERA_LOCATION
                )
                last_detection_time[person_name] = current_time
                best_confidence_score[person_name] = 0

        mask_color = (0, 255, 0) if class_index == 1 else (0, 0, 255)
        name_color = (255, 255, 0) if person_name else (0, 0, 255)

        label1 = f"{class_names[class_index]} ({confidence:.2f})"
        label2 = f"{person_name if person_name else 'Unknown'} ({sim_score:.2f})"

        cv2.rectangle(frame, (x1, y1), (x2, y2), mask_color, 2)
        cv2.putText(frame, label1, (x1, y1 - 30),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, mask_color, 2)
        cv2.putText(frame, label2, (x1, y1 - 10),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, name_color, 2)

    fps = 1 / (time.time() - start_time)
    cv2.putText(frame, f"FPS: {fps:.2f}", (20, 40),
                cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 255), 2)
    cv2.putText(frame, f"API: {API_URL}", (20, 70),
                cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)

    # ===== STREAM TO WEB =====
    update_frame(frame, fps=fps, persons_detected=current_frame_detections)

    cv2.imshow("Mask + Face Recognition (Video + CCTV + MongoDB)", frame)

    key = cv2.waitKey(1) & 0xFF
    if key == ord("q"):
        stop_event.set()
        break
    elif key == ord("c"):
        ts = time.strftime("%Y%m%d-%H%M%S")
        filename = os.path.join(SAVE_DIR, f"capture_{ts}.jpg")
        cv2.imwrite(filename, frame)
        print(f"[INFO] Saved: {filename}")

cv2.destroyAllWindows()
print("[INFO] Detection stopped.")
