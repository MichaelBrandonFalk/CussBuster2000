const elements = {
  fileInput: document.getElementById("file-input"),
  dropzone: document.getElementById("dropzone"),
  currentFile: document.getElementById("current-file"),
  customToggle: document.getElementById("custom-toggle"),
  customPanel: document.getElementById("custom-panel"),
  customWords: document.getElementById("custom-words"),
  allowToggle: document.getElementById("allow-toggle"),
  allowPanel: document.getElementById("allow-panel"),
  allowWords: document.getElementById("allow-words"),
  scanButton: document.getElementById("scan-button"),
  results: document.getElementById("results"),
};

const profaneWords = [
  "ass",
  "bitch",
  "shit",
  "bullshit",
  "fuck",
  "whore",
  "cunt",
  "niger",
  "dick",
  "penis",
  "porn",
  "sex",
  "vagina",
  "damn",
  "hell",
  "bastard",
  "piss",
  "motherfucker",
  "cock",
  "slut",
  "hoe",
  "goddamn",
  "oh my God",
  "God Damn",
  "Universe",
  "Drugs",
  "Yoga",
  "Astrology",
  "Magic",
  "Goddess",
  "Crystals",
  "Dios mio",
  "pinche",
  "cabron",
  "chinga",
  "Joder",
  "Mierda",
  "Pendejo",
  "Gilipollas",
  "Cono",
  "Higo de puta",
  "Me cago en",
  "Chingar",
  "Verga",
  "Puto",
  "Joto",
  "Jota",
  "Mayate",
  "Chingada",
  "Culero",
  "puta",
  "Chingasos",
  "Bicho",
];

let selectedFile = null;

function escapeRegExp(value) {
  return value.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
}

function maskWord(word) {
  if (word.length <= 1) {
    return "*";
  }
  return `${word[0]}${"*".repeat(word.length - 1)}`;
}

function normalizeToken(token) {
  return token.replace(/^\W+|\W+$/g, "").toLowerCase();
}

function maskToken(token) {
  const match = token.match(/^(\W*)(.*?)(\W*)$/);
  if (!match || !match[2]) {
    return token;
  }
  return `${match[1]}${maskWord(match[2])}${match[3]}`;
}

function loadSubtitle(content) {
  const entries = [];
  const blocks = content.trim().split(/\r?\n\r?\n/);
  const pattern = /(\d{2}:\d{2}:\d{2}[,.]\d{3})\s+-->\s+(\d{2}:\d{2}:\d{2}[,.]\d{3})/;

  for (const block of blocks) {
    let lines = block
      .split(/\r?\n/)
      .map((line) => line.trim())
      .filter(Boolean);
    if (!lines.length) {
      continue;
    }
    if (lines[0].startsWith("WEBVTT")) {
      lines = lines.slice(1);
    }
    if (!lines.length) {
      continue;
    }

    let timeLine = null;
    const textLines = [];
    for (const line of lines) {
      if (!timeLine && pattern.test(line)) {
        timeLine = line;
      } else if (timeLine) {
        textLines.push(line);
      }
    }

    if (!timeLine || !textLines.length) {
      continue;
    }

    const match = timeLine.match(pattern);
    entries.push({
      start: match[1],
      end: match[2],
      text: textLines.join(" "),
    });
  }

  return entries;
}

function parseCustomWords(raw) {
  return [...new Set(raw.split(/[\n,]+/).map((part) => part.trim()).filter(Boolean).map((word) => word.toLowerCase()))];
}

function buildProfanePattern(customWords = [], allowedWords = []) {
  const allowed = new Set(allowedWords);
  const merged = [...new Set([...profaneWords.map((word) => word.toLowerCase()), ...customWords])]
    .filter((word) => !allowed.has(word));
  if (!merged.length) {
    return /$^/g;
  }
  return new RegExp(`\\b(?:${merged.map(escapeRegExp).join("|")})\\b`, "gi");
}

function buildContext(text, word) {
  const words = text.split(/\s+/);
  const lowered = words.map((token) => normalizeToken(token));
  const index = lowered.indexOf(word.toLowerCase());
  if (index === -1) {
    return text;
  }

  const start = Math.max(0, index - 3);
  const end = Math.min(words.length, index + 4);
  const contextWords = words.slice(start, end);
  contextWords[index - start] = maskToken(words[index]);
  return contextWords.join(" ");
}

function scanEntries(entries, customWords = [], allowedWords = []) {
  const pattern = buildProfanePattern(customWords, allowedWords);
  const matches = [];
  for (const entry of entries) {
    const found = entry.text.matchAll(pattern);
    for (const match of found) {
      matches.push({
        word: match[0],
        timecode: entry.start,
        context: buildContext(entry.text, match[0]),
      });
    }
  }
  return matches;
}

function buildReport(sourceName, matches) {
  if (!matches.length) {
    return `No flagged language detected in ${sourceName}.`;
  }

  const lines = [`Flagged language report for: ${sourceName}`, ""];
  for (const match of matches) {
    lines.push(`${maskWord(match.word)} at ${match.timecode} | context: ...${match.context}...`);
  }
  return lines.join("\n");
}

function renderResults(sourceName, matches, report) {
  elements.results.innerHTML = "";

  const card = document.createElement("article");
  card.className = "result-card";

  const title = document.createElement("h3");
  title.textContent = sourceName;
  card.appendChild(title);

  const meta = document.createElement("p");
  meta.className = "result-meta";
  meta.textContent = `Matches found: ${matches.length}`;
  card.appendChild(meta);

  const preview = document.createElement("pre");
  preview.textContent = report;
  card.appendChild(preview);

  const button = document.createElement("button");
  button.type = "button";
  button.className = "download-button";
  button.textContent = "Download Report";
  button.addEventListener("click", () => {
    const blob = new Blob([report], { type: "text/plain;charset=utf-8" });
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.download = `${sourceName.replace(/\.[^.]+$/, "")}-cussbuster-report.txt`;
    link.click();
    URL.revokeObjectURL(url);
  });
  card.appendChild(button);

  elements.results.appendChild(card);
}

function updateCurrentFile() {
  elements.currentFile.textContent = selectedFile ? `Selected: ${selectedFile.name}` : "No file selected.";
}

function handleFiles(fileList) {
  selectedFile = fileList?.[0] || null;
  updateCurrentFile();
}

async function runScan() {
  if (!selectedFile) {
    window.alert("Choose a subtitle file first.");
    return;
  }

  const content = await selectedFile.text();
  const entries = loadSubtitle(content);
  const customWords = parseCustomWords(elements.customWords.value);
  const allowedWords = parseCustomWords(elements.allowWords.value);
  const matches = scanEntries(entries, customWords, allowedWords);
  const report = buildReport(selectedFile.name, matches);
  renderResults(selectedFile.name, matches, report);
}

elements.fileInput.addEventListener("change", (event) => {
  handleFiles(event.target.files);
});

["dragenter", "dragover"].forEach((eventName) => {
  elements.dropzone.addEventListener(eventName, (event) => {
    event.preventDefault();
    elements.dropzone.classList.add("dragging");
  });
});

["dragleave", "drop"].forEach((eventName) => {
  elements.dropzone.addEventListener(eventName, (event) => {
    event.preventDefault();
    elements.dropzone.classList.remove("dragging");
  });
});

elements.dropzone.addEventListener("drop", (event) => {
  handleFiles(event.dataTransfer.files);
});

elements.scanButton.addEventListener("click", () => {
  runScan().catch((error) => {
    console.error(error);
    window.alert(`Scan failed: ${error.message}`);
  });
});

elements.customToggle.addEventListener("click", () => {
  elements.customPanel.classList.toggle("hidden");
  elements.customToggle.textContent = elements.customPanel.classList.contains("hidden")
    ? "Add Custom Words"
    : "Hide Custom Words";
});

elements.allowToggle.addEventListener("click", () => {
  elements.allowPanel.classList.toggle("hidden");
  elements.allowToggle.textContent = elements.allowPanel.classList.contains("hidden")
    ? "Allow Custom Words"
    : "Hide Allowed Words";
});

updateCurrentFile();
