const API = "http://127.0.0.1:8000";

const homeScreen = document.getElementById("homeScreen");
const chatScreen = document.getElementById("chatScreen");
const chat = document.getElementById("chat");

const query = document.getElementById("query");
const chatInput = document.getElementById("chatInput");

const historyList = document.getElementById("historyList");
const historySearch = document.getElementById("historySearch");

// Buttons
document.getElementById("sendBtn").onclick = () => handleInput(query.value);
document.getElementById("chatSendBtn").onclick = () => handleInput(chatInput.value);
document.getElementById("newThreadBtn").onclick = createThread;

document.getElementById("fileInput").addEventListener("change", uploadFile);
document.getElementById("chatFileInput").addEventListener("change", uploadFile);

document.getElementById("videoInput").addEventListener("change", e => {
    if (e.target.files[0]) uploadVideo(e.target.files[0]);
});

document.getElementById("chatVideoInput").addEventListener("change", e => {
    if (e.target.files[0]) uploadVideo(e.target.files[0]);
});

// Enter send / Shift+Enter newline
[query, chatInput].forEach(box => {
    box.addEventListener("keydown", e => {
        if (e.key === "Enter" && !e.shiftKey) {
            e.preventDefault();
            handleInput(box.value);
        }
    });
});

// ---------------- Main Chat ----------------
async function handleInput(text) {
    text = text.trim();
    if (!text) return;

    // YouTube
    if (text.includes("youtube.com") || text.includes("youtu.be")) {
        switchToChat();

        const msg = addMessage("📺 Processing YouTube...", "bot");

        const res = await fetch(API + "/youtube/", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ url: text })
        });

        const data = await res.json();
        msg.innerHTML = data.error ? "⚠️ " + data.error : "✅ " + data.message;

        clearInputs();
        return;
    }

    switchToChat();
    addMessage(text, "user");
    clearInputs();

    const botMsg = addMessage("Typing...", "bot");

    const response = await fetch(
        API + "/chat_stream/?query=" + encodeURIComponent(text)
    );

    const reader = response.body.getReader();
    const decoder = new TextDecoder();

    let full = "";
    botMsg.innerHTML = "";

    while (true) {
        const { done, value } = await reader.read();
        if (done) break;

        full += decoder.decode(value);
        botMsg.innerHTML = formatOutput(full);
        chat.scrollTop = chat.scrollHeight;
    }

    loadThreads();
    chatInput.focus();
}

// ---------------- Format ----------------
function formatOutput(text) {
    return text.replace(/\[(\d+)\]/g,
        (_, n) => `<span class="citation" onclick="showSource(${n})">[${n}]</span>`
    );
}

// ---------------- Uploads ----------------
async function uploadFile(e) {
    const file = e.target.files[0];
    if (!file) return;

    switchToChat();
    const msg = addMessage("📄 Uploading file...", "bot");

    const form = new FormData();
    form.append("file", file);

    const res = await fetch(API + "/upload/", {
        method: "POST",
        body: form
    });

    const data = await res.json();
    msg.innerHTML = data.error ? "⚠️ " + data.error : "✅ " + data.message;
}

async function uploadVideo(file) {
    switchToChat();
    const msg = addMessage("🎬 Uploading video...", "bot");

    const form = new FormData();
    form.append("file", file);

    const res = await fetch(API + "/upload_video/", {
        method: "POST",
        body: form
    });

    const data = await res.json();
    msg.innerHTML = data.error ? "⚠️ " + data.error : "✅ " + data.message;
}

// ---------------- Summaries ----------------
async function summarizeLast() {
    switchToChat();
    const msg = addMessage("🧠 Summarizing source...", "bot");

    const res = await fetch(API + "/summarize_last/");
    const data = await res.json();

    msg.innerHTML = data.error ? "⚠️ " + data.error : data.summary;
}

async function summarizeVideo() {
    switchToChat();
    const msg = addMessage("🎥 Summarizing video...", "bot");

    const res = await fetch(API + "/summarize_video/");
    const data = await res.json();

    msg.innerHTML = data.error ? "⚠️ " + data.error : data.summary;
}

// ---------------- Sources ----------------
async function showSource(index) {
    const res = await fetch(API + "/sources/");
    const data = await res.json();

    alert(data[index] || "Source not found");
}

// ---------------- Threads ----------------
async function createThread() {
    await fetch(API + "/thread/new", { method: "POST" });

    chat.innerHTML = "";
    homeScreen.classList.remove("hidden");
    chatScreen.classList.add("hidden");

    loadThreads();
}

async function loadThreads() {
    const res = await fetch(API + "/threads/");
    const data = await res.json();

    renderThreads(data);
}

function renderThreads(items) {
    historyList.innerHTML = "";

    items.forEach(t => {
        const row = document.createElement("div");
        row.className = "history-item";

        row.innerHTML = `
      <span class="thread-name" onclick="openThread(${t.id})">${t.title}</span>
      <div class="thread-actions">
        <button onclick="renameThread(${t.id}, '${escapeQuotes(t.title)}')">✏️</button>
        <button onclick="deleteThread(${t.id})">🗑</button>
      </div>
    `;

        historyList.appendChild(row);
    });
}

async function openThread(id) {
    const res = await fetch(API + "/thread/" + id);
    const data = await res.json();

    switchToChat();
    chat.innerHTML = "";

    data.forEach(msg => {
        addMessage(msg.content, msg.role);
    });
}

async function renameThread(id, oldTitle) {
    const title = prompt("Rename thread:", oldTitle);
    if (!title) return;

    await fetch(API + "/thread/" + id + "/rename", {
        method: "PUT",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ title })
    });

    loadThreads();
}

async function deleteThread(id) {
    await fetch(API + "/thread/" + id, {
        method: "DELETE"
    });

    loadThreads();
}

function escapeQuotes(text) {
    return text.replace(/'/g, "\\'");
}

// ---------------- Search ----------------
historySearch.addEventListener("input", async () => {
    const q = historySearch.value.toLowerCase();

    const res = await fetch(API + "/threads/");
    const data = await res.json();

    const filtered = data.filter(t =>
        t.title.toLowerCase().includes(q)
    );

    renderThreads(filtered);
});

// ---------------- Export ----------------
function exportChat() {
    const messages = document.querySelectorAll(".message");
    if (!messages.length) return;

    let text = "AI Media Assistant Export\n\n";

    messages.forEach(m => {
        const role = m.classList.contains("user") ? "User" : "Assistant";
        text += role + ": " + m.innerText + "\n\n";
    });

    const blob = new Blob([text], { type: "text/plain" });
    const link = document.createElement("a");

    link.href = URL.createObjectURL(blob);
    link.download = "chat_export.txt";
    link.click();
}

// ---------------- Helpers ----------------
function addMessage(text, type) {
    const div = document.createElement("div");
    div.className = "message " + type;
    div.innerHTML = text;

    chat.appendChild(div);
    chat.scrollTop = chat.scrollHeight;

    return div;
}

function switchToChat() {
    homeScreen.classList.add("hidden");
    chatScreen.classList.remove("hidden");
}

function clearInputs() {
    query.value = "";
    chatInput.value = "";
}

function quickAsk(text) {
    query.value = text;
}

window.onload = loadThreads;