const sourceLanguage = document.getElementById("sourceLanguage");
const targetLanguage = document.getElementById("targetLanguage");
const inputText = document.getElementById("inputText");
const charCount = document.getElementById("charCount");
const translateButton = document.getElementById("translateButton");
const errorBox = document.getElementById("errorBox");
const resultEl = document.getElementById("result");
const copyButton = document.getElementById("copyButton");
const speakButton = document.getElementById("speakButton");
const swapButton = document.getElementById("swapButton");

let lastTranslation = "";

// --- Character counter ---
inputText.addEventListener("input", () => {
    charCount.textContent = inputText.value.length;
});

// ---target languages ---
swapButton.addEventListener("click", () => {
    const temp = sourceLanguage.value;
    sourceLanguage.value = targetLanguage.value;
    targetLanguage.value = temp;
});

// --- Helpers ---
function showError(message) {
    errorBox.textContent = message;
    errorBox.hidden = false;
}

function hideError() {
    errorBox.hidden = true;
    errorBox.textContent = "";
}

function setLoading(isLoading) {
    translateButton.disabled = isLoading;
    translateButton.textContent = isLoading ? "Translating..." : "Translate";
}

// --- Translate ---
async function handleTranslate() {
    hideError();

    const text = inputText.value.trim();
    const source = sourceLanguage.value;
    const target = targetLanguage.value;

    if (!text) {
        showError("Please enter some text.");
        return;
    }

    if (source === target) {
        showError("Source and target languages must be different.");
        return;
    }

    setLoading(true);
    resultEl.textContent = "";

    try {
        const response = await fetch("/translate", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ text, source, target }),
        });

        const data = await response.json();

        if (!response.ok) {
            showError(data.error || "Translation failed. Please try again.");
            resultEl.textContent = "Your translation will appear here.";
            return;
        }

        lastTranslation = data.translation;
        resultEl.textContent = lastTranslation;
    } catch (err) {
        showError("Could not reach the server. Check your connection and try again.");
        resultEl.textContent = "Your translation will appear here.";
    } finally {
        setLoading(false);
    }
}

translateButton.addEventListener("click", handleTranslate);

// Allow Ctrl/Cmd+Enter to translate from the textarea
inputText.addEventListener("keydown", (e) => {
    if ((e.ctrlKey || e.metaKey) && e.key === "Enter") {
        handleTranslate();
    }
});

// --- Copy ---
copyButton.addEventListener("click", async () => {
    if (!lastTranslation) {
        showError("Nothing to copy yet — translate some text first.");
        return;
    }

    try {
        await navigator.clipboard.writeText(lastTranslation);
        const original = copyButton.textContent;
        copyButton.textContent = "Copied!";
        setTimeout(() => (copyButton.textContent = original), 1500);
    } catch (err) {
        showError("Couldn't copy to clipboard.");
    }
});

// --- Speak (browser Text-to-Speech) ---
speakButton.addEventListener("click", () => {
    if (!lastTranslation) {
        showError("Nothing to speak yet — translate some text first.");
        return;
    }

    if (!("speechSynthesis" in window)) {
        showError("Text-to-speech isn't supported in this browser.");
        return;
    }

    const utterance = new SpeechSynthesisUtterance(lastTranslation);
    utterance.lang = targetLanguage.value;
    window.speechSynthesis.cancel(); // stop any ongoing speech first
    window.speechSynthesis.speak(utterance);
});
