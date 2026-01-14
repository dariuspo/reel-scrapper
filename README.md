
# Whisper Speech-to-Text API on Google Cloud Run

Run Local
uvicorn main:app --host 0.0.0.0 --port 8000

This project deploys an audio transcription service (OpenAI Whisper) to Google Cloud using Docker and Cloud Run.

It exposes a REST API endpoint:
POST /transcribe
that accepts an audio file and returns the transcript.

---

## 1. Prerequisites

Install:

- Google Cloud SDK  
- Docker  
- A Google Cloud Project with billing enabled

Login and select project:

gcloud auth login
gcloud config set project YOUR_PROJECT_ID

Enable required services:

gcloud services enable run.googleapis.com cloudbuild.googleapis.com

---

## 2. Project Structure

.
├── main.py
├── requirements.txt
├── Dockerfile
└── README.md

---

## 3. Application Code

### main.py

from fastapi import FastAPI, UploadFile
import whisper
import tempfile

app = FastAPI()
model = whisper.load_model("large")

@app.post("/transcribe")
async def transcribe(file: UploadFile):
    with tempfile.NamedTemporaryFile(delete=False) as tmp:
        tmp.write(await file.read())
        path = tmp.name

    result = model.transcribe(path, language="id")
    return {"text": result["text"]}

### requirements.txt

fastapi
uvicorn
openai-whisper
torch
ffmpeg-python

### Dockerfile

FROM python:3.10

RUN apt-get update && apt-get install -y ffmpeg

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY main.py .

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8080"]

---

## 4. Build Docker Image

gcloud builds submit --tag gcr.io/YOUR_PROJECT_ID/whisper-api

---

## 5. Deploy to Cloud Run

gcloud run deploy whisper-api \
  --image gcr.io/YOUR_PROJECT_ID/whisper-api \
  --platform managed \
  --region asia-southeast2 \
  --memory 8Gi \
  --cpu 4 \
  --allow-unauthenticated

---

## 6. Test API

curl -X POST \
  https://whisper-api-xxxxx.a.run.app/transcribe \
  -F "file=@sample.wav"

---

## 7. Flutter Example

final request = http.MultipartRequest(
  'POST',
  Uri.parse('https://whisper-api-xxxxx.a.run.app/transcribe'),
);

request.files.add(
  await http.MultipartFile.fromPath('file', audioPath),
);

final response = await request.send();
final body = await response.stream.bytesToString();
print(body);

---
