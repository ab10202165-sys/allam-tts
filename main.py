import io
import edge_tts
from fastapi import FastAPI, Query, HTTPException
from fastapi.responses import StreamingResponse
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

VOICES = {
    "hamed": "ar-SA-HamedNeural",
    "zariyah": "ar-SA-ZariyahNeural",
    "ismael": "ar-DZ-IsmaelNeural",
    "amina": "ar-DZ-AminaNeural",
    "hamdan": "ar-AE-HamdanNeural",
    "fatima": "ar-AE-FatimaNeural",
    "shakir": "ar-EG-ShakirNeural",
    "salma": "ar-EG-SalmaNeural",
    "taim": "ar-JO-TaimNeural",
    "sana": "ar-JO-SanaNeural",
    "fahed": "ar-KW-FahedNeural",
    "noura": "ar-KW-NouraNeural",
    "laith": "ar-SY-LaithNeural",
    "bassel": "ar-IQ-BasselNeural",
}

@app.get("/")
async def health():
    return {"status": "ok", "service": "Allam Edge TTS"}

@app.get("/tts")
async def tts(
    text: str = Query(..., min_length=1, max_length=600),
    voice: str = Query("ar-SA-HamedNeural"),
):
    v = voice.strip()
    selected = VOICES.get(v, v if (v.startswith("ar-") and v.endswith("Neural")) else "ar-SA-HamedNeural")
    try:
        communicate = edge_tts.Communicate(text=text.strip(), voice=selected)
        buf = io.BytesIO()
        async for chunk in communicate.stream():
            if chunk.get("type") == "audio":
                buf.write(chunk["data"])
        data = buf.getvalue()
        if not data:
            raise RuntimeError("Empty audio")
        return StreamingResponse(
            io.BytesIO(data),
            media_type="audio/mpeg",
            headers={"Cache-Control": "no-store"},
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
