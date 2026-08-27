# Language Translator

A simple web app that translates text between languages. Built with Python,
Flask, and a free translation library — no API key needed.

## Features

- Translate between 10 languages (English, Urdu, Hindi, Arabic, French,
  Spanish, German, Chinese, Turkish, Punjabi)
- Swap source/target languages with one click
- Copy translation to clipboard
- Text-to-speech playback of the translation
- Input validation (empty text, same source/target, text too long)
- Error handling if the translation service fails

## How to run it

1. Open this folder in VS Code (or any terminal).

2. Create a virtual environment:
   ```
   python -m venv venv
   ```

3. Activate it.
   - Windows: `venv\Scripts\activate`
   - Mac/Linux: `source venv/bin/activate`

4. Install the dependencies:
   ```
   pip install -r requirements.txt
   ```

5. Run the app:
   ```
   python app.py
   ```

6. Open your browser at `http://127.0.0.1:5000`

## Project structure

```
language_translator/
├── app.py              # Flask backend
├── requirements.txt    # Python packages
├── templates/
│   └── index.html      # Web page
└── static/
    ├── style.css        # Styling
    └── script.js        # Frontend logic
```

## Why deep-translator instead of Google Cloud Translation?

The original plan used Google Cloud Translation, which needs a Google
Cloud account, billing enabled, and API credentials — a lot of setup for
a student/portfolio project. This version uses the `deep-translator`
library instead, which calls Google Translate's free web interface and
needs no key at all. It works the same way from the app's point of view.

If you later want to switch to Google Cloud Translation (for example, for
a client project that needs guaranteed uptime and higher volume), only
`app.py`'s `translate()` function needs to change — everything else
(routes, frontend, validation) stays exactly the same.

## What to tell your teacher

**Purpose:** A web-based language translation tool built with Python and
Flask. The user enters text, picks source and target languages, and the
app returns the translated text.

**Why Flask:** Flask is a lightweight Python web framework used here to
handle HTTP requests, talk to the translation service, and send results
back to the browser.

**What happens on Translate:** The browser sends the text and chosen
languages to the `/translate` endpoint as JSON via a POST request. Flask
validates the input, calls the translation library, and returns the
result as JSON, which JavaScript then displays on the page.
