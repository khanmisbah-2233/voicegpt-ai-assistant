const form = document.querySelector("#chatForm");
const input = document.querySelector("#textInput");
const recordButton = document.querySelector("#recordButton");
const transcript = document.querySelector("#transcript");
const statusBox = document.querySelector("#status");
const audio = document.querySelector("#replyAudio");
const shell = document.querySelector(".shell");
const emptyState = document.querySelector("#emptyState");
const promptChips = document.querySelectorAll(".prompt-chip");
const newChatButton = document.querySelector(".new-chat");

const browserSttEnabled = shell.dataset.browserStt === "true";
const browserTtsEnabled = shell.dataset.browserTts === "true";
const wakeWordEnabled = shell.dataset.wakeWordEnabled === "true";
const wakeWords = (shell.dataset.wakeWords || "")
  .split("|")
  .map((word) => word.trim().toLowerCase())
  .filter(Boolean);
const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;

let recorder;
let chunks = [];

function setStatus(text) {
  statusBox.textContent = text;
  statusBox.classList.remove("thinking", "listening", "error");
  const state = text.toLowerCase();
  if (state === "thinking") statusBox.classList.add("thinking");
  if (state === "listening" || state === "recording") statusBox.classList.add("listening");
  if (state === "error" || state === "unsupported" || state === "mic blocked") {
    statusBox.classList.add("error");
  }
}

function addMessage(role, text, meta = "") {
  if (emptyState) emptyState.remove();
  const bubble = document.createElement("div");
  bubble.className = `message ${role}`;
  const content = document.createElement("div");
  content.className = "message-content";
  const label = document.createElement("span");
  label.className = "meta";
  label.textContent = meta || (role === "user" ? "You" : "Assistant");
  const body = document.createElement("div");
  body.textContent = text;
  content.append(label, body);
  bubble.append(content);
  transcript.appendChild(bubble);
  bubble.scrollIntoView({ behavior: "smooth", block: "end" });
}

function sendText(text) {
  const value = text.trim();
  if (!value) return Promise.resolve();
  const formData = new FormData();
  formData.append("text", value);
  return sendPayload(formData);
}

function speakInBrowser(text) {
  if (!("speechSynthesis" in window)) return;
  const utterance = new SpeechSynthesisUtterance(text);
  utterance.rate = 1;
  window.speechSynthesis.cancel();
  window.speechSynthesis.speak(utterance);
}

function extractWakeCommand(text) {
  const spoken = text.trim();
  const normalized = spoken.toLowerCase().replace(/[.,!?]/g, "").replace(/\s+/g, " ");
  if (!wakeWordEnabled) return spoken;

  for (const wakeWord of wakeWords) {
    if (normalized === wakeWord) return "";
    if (normalized.startsWith(`${wakeWord} `)) {
      return spoken.slice(wakeWord.length).trim().replace(/^[,.\s]+/, "");
    }
  }
  return null;
}

async function sendPayload(formData) {
  setStatus("Thinking");
  const response = await fetch("/api/chat", { method: "POST", body: formData });
  const data = await response.json();
  if (!response.ok) {
    throw new Error(data.error || "Request failed.");
  }
  addMessage("user", data.user_text, "You");
  addMessage("assistant", data.assistant_text, `Assistant - ${data.elapsed_seconds}s`);
  if (data.audio_base64) {
    audio.src = `data:audio/${data.audio_format};base64,${data.audio_base64}`;
    await audio.play().catch(() => {});
  } else if (data.browser_tts || browserTtsEnabled) {
    speakInBrowser(data.assistant_text);
  }
  setStatus(data.should_stop ? "Stopped" : "Ready");
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  const text = input.value.trim();
  if (!text) return;
  input.value = "";
  try {
    await sendText(text);
  } catch (error) {
    setStatus("Error");
    addMessage("system", error.message, "System");
  }
});

promptChips.forEach((button) => {
  button.addEventListener("click", async () => {
    try {
      await sendText(button.textContent || "");
    } catch (error) {
      setStatus("Error");
      addMessage("system", error.message, "System");
    }
  });
});

if (newChatButton) {
  newChatButton.addEventListener("click", () => window.location.reload());
}

function recordWithBrowserSpeech() {
  if (!SpeechRecognition) {
    setStatus("Unsupported");
    addMessage("system", "Browser speech recognition is not available in this browser.", "Microphone");
    return;
  }

  const recognition = new SpeechRecognition();
  recognition.lang = "en-US";
  recognition.interimResults = false;
  recognition.maxAlternatives = 1;
  recognition.onstart = () => {
    recordButton.classList.add("recording");
    setStatus("Listening");
  };
  recognition.onerror = (event) => {
    recordButton.classList.remove("recording");
    setStatus("Error");
    addMessage("system", event.error || "Speech recognition failed.", "Microphone");
  };
  recognition.onend = () => recordButton.classList.remove("recording");
  recognition.onresult = async (event) => {
    const text = event.results[0][0].transcript;
    const command = extractWakeCommand(text);
    if (command === null) {
      setStatus("Ready");
      addMessage("system", 'Say "Hey Assistant" before your voice command.', "Wake word");
      return;
    }
    if (!command) {
      setStatus("Ready");
      addMessage("system", "Wake word detected. Please say a command after it.", "Wake word");
      return;
    }
    const formData = new FormData();
    formData.append("text", command);
    try {
      await sendPayload(formData);
    } catch (error) {
      setStatus("Error");
      addMessage("system", error.message, "System");
    }
  };
  recognition.start();
}

async function recordWithServerStt() {
  if (recorder && recorder.state === "recording") {
    recorder.stop();
    return;
  }

  try {
    const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
    chunks = [];
    recorder = new MediaRecorder(stream);
    recorder.ondataavailable = (event) => chunks.push(event.data);
    recorder.onstop = async () => {
      recordButton.classList.remove("recording");
      stream.getTracks().forEach((track) => track.stop());
      const blob = new Blob(chunks, { type: "audio/webm" });
      const formData = new FormData();
      formData.append("audio", blob, "recording.webm");
      try {
        await sendPayload(formData);
      } catch (error) {
        setStatus("Error");
        addMessage("system", error.message, "System");
      }
    };
    recorder.start();
    recordButton.classList.add("recording");
    setStatus("Recording");
  } catch (error) {
    setStatus("Mic blocked");
    addMessage("system", error.message, "Microphone");
  }
}

recordButton.addEventListener("click", async () => {
  if (browserSttEnabled) {
    recordWithBrowserSpeech();
    return;
  }
  await recordWithServerStt();
});
