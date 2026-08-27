"""
Language Translator — Flask backend
------------------------------------
A small, production-style Flask app that translates text between
languages and serves a simple web UI.

Translation engine: deep-translator (uses Google Translate's free
web endpoint under the hood). No API key or billing account needed,
which makes this easy to run and demo. If you later get a Google
Cloud Translation API key, swap `translate_text()` for the Cloud
client — the rest of the app (routes, validation, error handling,
frontend) stays the same.
"""

import logging

from flask import Flask, jsonify, render_template, request
from deep_translator import GoogleTranslator, MyMemoryTranslator
from deep_translator.exceptions import LanguageNotSupportedException


# App setup


app = Flask(__name__)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)
logger = logging.getLogger(__name__)
SUPPORTED_LANGUAGES = {
    "English": "en",
    "Urdu": "ur",
    "Hindi": "hi",
    "Arabic": "ar",
    "French": "fr",
    "Spanish": "es",
    "German": "de",
    "Chinese (Simplified)": "zh-CN",
    "Turkish": "tr",
    "Punjabi": "pa",
}

MAX_INPUT_LENGTH = 2000  # characters — keeps requests fast and abuse-resistant

# MyMemory (the fallback engine) expects locale-style codes 
# not the plain codes Google uses (e.g. "en"). This maps our dropdown
# codes to MyMemory's equivalents so the fallback actually works.
MYMEMORY_CODE_MAP = {
    "en": "en-GB",
    "ur": "ur-PK",
    "hi": "hi-IN",
    "ar": "ar-SA",
    "fr": "fr-FR",
    "es": "es-ES",
    "de": "de-DE",
    "zh-CN": "zh-CN",
    "tr": "tr-TR",
    "pa": "pa-IN",
}


def translate_text(text: str, source: str, target: str) -> str:
    """
    Translate `text` from `source` to `target`.

    Tries Google Translate first. Google's free endpoint is scraped
    (not an official API), so it occasionally fails to return a parseable
    result — e.g. TranslationNotFound — usually because of a temporary
    block or hiccup on Google's side, not a bug in this app. When that
    happens, we automatically retry with MyMemory, a second free
    translation engine, so the user still gets a result.

    Raises the original exception if both engines fail.
    """
    try:
        return GoogleTranslator(source=source, target=target).translate(text)
    except LanguageNotSupportedException:
        raise
    except Exception as google_error:
        logger.warning(
            "Google Translate failed (%s); falling back to MyMemory", google_error
        )
        try:
            mymemory_source = MYMEMORY_CODE_MAP.get(source, source)
            mymemory_target = MYMEMORY_CODE_MAP.get(target, target)
            return MyMemoryTranslator(
                source=mymemory_source, target=mymemory_target
            ).translate(text)
        except Exception:
            logger.exception("Fallback translator (MyMemory) also failed")
            raise google_error



# Routes


@app.route("/")
def home():
    """Render the main translator page."""
    return render_template("index.html", languages=SUPPORTED_LANGUAGES)


@app.route("/translate", methods=["POST"])
def translate():
    """
    Accept JSON: { "text": str, "source": "en", "target": "ur" }
    Return JSON: { "translation": str } on success,
                 { "error": str } with a 4xx/5xx status on failure.
    """
    data = request.get_json(silent=True)

    if not data:
        return jsonify(error="Request must be valid JSON."), 400

    text = (data.get("text") or "").strip()
    source = (data.get("source") or "").strip()
    target = (data.get("target") or "").strip()

    # --- Validation ---
    if not text:
        return jsonify(error="Please enter some text to translate."), 400

    if len(text) > MAX_INPUT_LENGTH:
        return jsonify(
            error=f"Text is too long (max {MAX_INPUT_LENGTH} characters)."
        ), 400

    if not source or not target:
        return jsonify(error="Source and target languages are required."), 400

    if source == target:
        return jsonify(error="Source and target languages must be different."), 400

    # --- Translation ---
    try:
        translated = translate_text(text, source, target)
    except LanguageNotSupportedException:
        return jsonify(error="One of the selected languages isn't supported."), 400
    except Exception:
        
        logger.exception("Translation failed for source=%s target=%s", source, target)
        return jsonify(error="Translation failed. Please try again."), 502

    if not translated:
        return jsonify(error="Translation failed. Please try again."), 502

    return jsonify(translation=translated)


@app.route("/health")
def health():
    """Simple health-check endpoint (useful for deployment platforms)."""
    return jsonify(status="ok")



# Entry point


if __name__ == "__main__":
   
    app.run(debug=True)
