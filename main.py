from fastapi import FastAPI, Form
import subprocess, json, uuid, os, re
import whisper
from geopy.geocoders import Nominatim

app = FastAPI()
model = whisper.load_model("tiny")  # fastest
geolocator = Nominatim(user_agent="reel_mapper")

def get_metadata(url):
    result = subprocess.check_output(["yt-dlp", "--dump-single-json", url])
    data = json.loads(result)
    return {
        "caption": data.get("description", ""),
        "tagged_location": data.get("location"),
        "title": data.get("title", "")
    }

def extract_audio_and_transcribe(url):
    job = str(uuid.uuid4())
    audio_file = f"{job}.wav"

    subprocess.run([
        "yt-dlp",
        "-f", "bestaudio",
        "--extract-audio",
        "--audio-format", "wav",
        "-o", audio_file,
        url
    ], check=True)

    result = model.transcribe(audio_file)
    os.remove(audio_file)

    return result["text"]

def extract_place(text):
    # simple NER (production: spaCy / OpenAI)
    matches = re.findall(r"\b[A-Z][a-zA-Z]+(?:\s[A-Z][a-zA-Z]+)*\b", text)
    return matches[0] if matches else None

def geocode(place):
    loc = geolocator.geocode(place)
    if not loc:
        return None
    return {"lat": loc.latitude, "lng": loc.longitude}

@app.post("/reel-to-map")
def reel_to_map(reel_url: str = Form(...)):
    meta = get_metadata(reel_url)
    transcript = extract_audio_and_transcribe(reel_url)

    combined_text = f"""
    {meta['tagged_location']}
    {meta['caption']}
    {transcript}
    """

    place = meta["tagged_location"] or extract_place(combined_text)
    coords = geocode(place) if place else None

    return {
        "reel_url": reel_url,
        "caption": meta["caption"],
        "audio_transcript": transcript,
        "detected_place": place,
        "coordinates": coords
    }
