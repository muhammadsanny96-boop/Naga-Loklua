"""
Creates 2 custom Indonesian Gen-Z Voice Design personas (1 Male, 1 Female) using
`gemini-3.8-flash-tts` (`POST /v1beta/voices`) and synthesizes a 9-second Kandangan
Baarak Naga Gen-Z edutainment hook audition for each voice.
"""
import base64
import json
import os
from dotenv import load_dotenv
from google import genai

load_dotenv(os.path.expanduser("~/.env"))

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DIR = os.path.join(ROOT, "out", "vo_audition")
VOICES_JSON = os.path.join(ROOT, "audio_pipeline", "gemini_voices.json")
os.makedirs(OUT_DIR, exist_ok=True)

client = genai.Client(http_options={"api_version": "v1beta"})

HOOK_TEXT = (
    "Tahukah kamu? Di Kandangan, Kalimantan Selatan, ada tradisi Baarak Naga yang katanya "
    "sering banget bikin hujan turun! <short pause> Nah, awal mulanya berdasarkan cerita rakyat "
    "Sungai Amandit, kisah ini bermula dari sepasang suami istri penangguk ikan."
)

PERSONAS = [
    {
        "key": "male_genz",
        "filename": "gemini_01_cowok_genz.wav",
        "display_name": "Naga Loklua GenZ Male Creator",
        "gender": "male",
        "language_code": "id-ID",
        "prompt": (
            "A charismatic young Indonesian Gen-Z male content creator in his early 20s with a "
            "completely natural native Jakarta-Indonesian conversational accent, warm clear vocal "
            "texture, natural breathiness, speaking casually and expressively like a popular "
            "Indonesian TikTok and Reels folklore storyteller—never robotic or stiff."
        ),
        "style": (
            "curious, relatable, natural Indonesian Gen-Z TikTok and Reels storyteller, "
            "conversational and engaging with warm expressive intonation and crisp pacing"
        ),
    },
    {
        "key": "female_genz",
        "filename": "gemini_02_cewek_genz.wav",
        "display_name": "Naga Loklua GenZ Female Creator",
        "gender": "female",
        "language_code": "id-ID",
        "prompt": (
            "A bright, expressive young Indonesian Gen-Z female content creator in her early 20s "
            "with a completely natural native Indonesian conversational accent, warm friendly vocal "
            "timbre, natural breathiness, speaking casually and engagingly like a beloved "
            "Indonesian Reels and YouTube Shorts folklore storyteller—never robotic or stiff."
        ),
        "style": (
            "curious, lively, warm Indonesian Gen-Z Reels storyteller, conversational and "
            "captivating with natural human breathing and expressive emphasis"
        ),
    },
]


def main():
    saved_voices = {}
    if os.path.exists(VOICES_JSON):
        try:
            saved_voices = json.load(open(VOICES_JSON, encoding="utf-8"))
        except Exception:
            saved_voices = {}

    for p in PERSONAS:
        voice_id = saved_voices.get(p["key"], {}).get("id")
        if not voice_id:
            print(f"Creating Voice Design persona: {p['display_name']}...")
            created = client.voices.create(
                store=True,
                voice={
                    "model": "gemini-3.8-flash-tts",
                    "type": "prompted",
                    "display_name": p["display_name"],
                    "gender": p["gender"],
                    "language_code": p["language_code"],
                    "prompted": {"input": p["prompt"]},
                },
            )
            voice_id = created.id
            saved_voices[p["key"]] = {
                "id": voice_id,
                "display_name": p["display_name"],
                "gender": p["gender"],
                "language_code": p["language_code"],
            }
            with open(VOICES_JSON, "w", encoding="utf-8") as f:
                json.dump(saved_voices, f, indent=2)
            print(f"  Created voice ID: {voice_id}")
        else:
            print(f"Reusing existing Voice Design ID for {p['key']}: {voice_id}")

        print(f"Synthesizing Gen-Z audition clip -> {p['filename']}...")
        interaction = client.interactions.create(
            model="gemini-3.8-flash-tts",
            input=[
                {
                    "type": "user_input",
                    "content": [
                        {
                            "type": "text",
                            "text": HOOK_TEXT,
                            "annotations": [
                                {
                                    "type": "speech_metadata",
                                    "style": p["style"],
                                }
                            ],
                        }
                    ],
                }
            ],
            response_format={"type": "audio"},
            generation_config={"speech_config": [{"voice": voice_id}]},
        )

        audio_bytes = base64.b64decode(interaction.output_audio.data)
        out_path = os.path.join(OUT_DIR, p["filename"])
        with open(out_path, "wb") as f:
            f.write(audio_bytes)
        print(f"  Saved {out_path} ({len(audio_bytes) / 1024:.1f} KB)")


if __name__ == "__main__":
    main()
