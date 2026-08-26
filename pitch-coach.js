const DEFAULT_VOICE_ID = "21m00Tcm4TlvDq8ikWAM";
const STORAGE_KEYS = {
  gemini: "pitch-coach-v2-gemini-key",
  model: "pitch-coach-v2-gemini-model",
  elevenLabs: "pitch-coach-v2-elevenlabs-key",
  voiceId: "pitch-coach-v2-voice-id",
};
function closeApiNotice() {
    document.getElementById("apiNotice").style.display = "none";
}

const el = {
  geminiKey: document.getElementById("geminiKey"),
  geminiModel: document.getElementById("geminiModel"),
  elevenLabsKey: document.getElementById("elevenLabsKey"),
  voiceId: document.getElementById("voiceId"),
  saveConfigButton: document.getElementById("saveConfigButton"),
  clearConfigButton: document.getElementById("clearConfigButton"),
  configStatus: document.getElementById("configStatus"),
  investorMode: document.getElementById("investorMode"),
  startupStage: document.getElementById("startupStage"),
  recordButton: document.getElementById("recordButton"),
  recordButtonText: document.getElementById("recordButtonText"),
  recordingStatus: document.getElementById("recordingStatus"),
  pitchInput: document.getElementById("pitchInput"),
  analyzeButton: document.getElementById("analyzeButton"),
  samplePitchButton: document.getElementById("samplePitchButton"),
  speakButton: document.getElementById("speakButton"),
  emptyState: document.getElementById("emptyState"),
  loadingState: document.getElementById("loadingState"),
  results: document.getElementById("results"),
  innovationScore: document.getElementById("innovationScore"),
  marketScore: document.getElementById("marketScore"),
  executionScore: document.getElementById("executionScore"),
  overallScore: document.getElementById("overallScore"),
  verdictText: document.getElementById("verdictText"),
  coachSummary: document.getElementById("coachSummary"),
  strengthsList: document.getElementById("strengthsList"),
  weaknessesList: document.getElementById("weaknessesList"),
  suggestionsList: document.getElementById("suggestionsList"),
  generateFollowUpsButton: document.getElementById("generateFollowUpsButton"),
  followUpQuestionsSection: document.getElementById("followUpQuestionsSection"),
  followUpQuestionOne: document.getElementById("followUpQuestionOne"),
  followUpQuestionTwo: document.getElementById("followUpQuestionTwo"),
  followUpQuestionThree: document.getElementById("followUpQuestionThree"),
  followUpAnswerOne: document.getElementById("followUpAnswerOne"),
  followUpAnswerTwo: document.getElementById("followUpAnswerTwo"),
  followUpAnswerThree: document.getElementById("followUpAnswerThree"),
  analyzeDeeperButton: document.getElementById("analyzeDeeperButton"),
  rewritePitchButton: document.getElementById("rewritePitchButton"),
  speakDeeperButton: document.getElementById("speakDeeperButton"),
  deeperLoadingState: document.getElementById("deeperLoadingState"),
  deeperResults: document.getElementById("deeperResults"),
  deeperVerdict: document.getElementById("deeperVerdict"),
  deeperSummary: document.getElementById("deeperSummary"),
  riskList: document.getElementById("riskList"),
  gtmList: document.getElementById("gtmList"),
  nextMovesList: document.getElementById("nextMovesList"),
  rewriteResults: document.getElementById("rewriteResults"),
  shortPitch: document.getElementById("shortPitch"),
  longPitch: document.getElementById("longPitch"),
};

let recognition;
let isRecording = false;
let latestPitch = "";
let latestAnalysis = null;
let latestFollowUps = null;
let latestSpokenText = "";

init();

function init() {
  hydrateConfig();
  wireEvents();
  setupSpeechRecognition();
}

function hydrateConfig() {
  el.geminiKey.value = localStorage.getItem(STORAGE_KEYS.gemini) || "";
  el.geminiModel.value = localStorage.getItem(STORAGE_KEYS.model) || el.geminiModel.value;
  el.elevenLabsKey.value = localStorage.getItem(STORAGE_KEYS.elevenLabs) || "";
  el.voiceId.value = localStorage.getItem(STORAGE_KEYS.voiceId) || "";
}

function wireEvents() {
  el.saveConfigButton.addEventListener("click", saveConfig);
  el.clearConfigButton.addEventListener("click", clearConfig);
  el.recordButton.addEventListener("click", toggleRecording);
  el.samplePitchButton.addEventListener("click", loadSamplePitch);
  el.analyzeButton.addEventListener("click", analyzePitch);
  el.speakButton.addEventListener("click", () => speakText(latestSpokenText));
  el.generateFollowUpsButton.addEventListener("click", generateFollowUps);
  el.analyzeDeeperButton.addEventListener("click", analyzeDeeper);
  el.rewritePitchButton.addEventListener("click", rewritePitch);
  el.speakDeeperButton.addEventListener("click", () => speakText(el.deeperSummary.textContent));
}

function setupSpeechRecognition() {
  const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;

  if (!SpeechRecognition) {
    el.recordButton.disabled = true;
    setStatus("Speech recognition is unavailable in this browser. Text input still works.");
    return;
  }

  recognition = new SpeechRecognition();
  recognition.lang = "en-US";
  recognition.continuous = false;
  recognition.interimResults = true;

  recognition.onstart = () => {
    isRecording = true;
    el.recordButton.classList.add("recording");
    el.recordButtonText.textContent = "Stop";
    setStatus("Listening...");
  };

  recognition.onresult = (event) => {
    const transcript = Array.from(event.results)
      .map((result) => result[0].transcript)
      .join(" ");
    el.pitchInput.value = transcript.trim();
  };

  recognition.onerror = (event) => {
    setStatus(`Speech recognition error: ${event.error}`);
  };

  recognition.onend = () => {
    isRecording = false;
    el.recordButton.classList.remove("recording");
    el.recordButtonText.textContent = "Record";
    setStatus(el.pitchInput.value.trim() ? "Pitch captured." : "Ready when you are.");
  };
}

function saveConfig() {
  localStorage.setItem(STORAGE_KEYS.gemini, el.geminiKey.value.trim());
  localStorage.setItem(STORAGE_KEYS.model, el.geminiModel.value);
  localStorage.setItem(STORAGE_KEYS.elevenLabs, el.elevenLabsKey.value.trim());
  localStorage.setItem(STORAGE_KEYS.voiceId, el.voiceId.value.trim());
  el.configStatus.textContent = "Saved locally in this browser.";
}

function clearConfig() {
  Object.values(STORAGE_KEYS).forEach((key) => localStorage.removeItem(key));
  el.geminiKey.value = "";
  el.elevenLabsKey.value = "";
  el.voiceId.value = "";
  el.configStatus.textContent = "Config cleared.";
}

function toggleRecording() {
  if (!recognition) return;
  if (isRecording) recognition.stop();
  else recognition.start();
}

function loadSamplePitch() {
  el.pitchInput.value =
    "We are building an AI platform that helps college students find internships by matching their projects, skills, and career goals with recruiter needs. Students get resume feedback and role recommendations, while recruiters get ranked candidate shortlists for entry-level roles.";
  setStatus("Sample pitch loaded.");
}

async function analyzePitch() {
  const pitch = el.pitchInput.value.trim();
  if (!pitch) return setStatus("Add a pitch first.");
  if (!el.geminiKey.value.trim()) return setStatus("Add a Gemini API key first.");

  latestPitch = pitch;
  latestAnalysis = null;
  latestFollowUps = null;
  latestSpokenText = "";
  showPrimaryLoading(true);

  try {
    const analysis = normalizeAnalysis(
      await geminiJson(buildAnalysisPrompt(pitch), 0.45)
    );
    latestAnalysis = analysis;
    latestSpokenText = analysis.summary;
    renderAnalysis(analysis);
    setStatus("Analysis complete.");
  } catch (error) {
    setStatus(getReadableError(error));
  } finally {
    showPrimaryLoading(false);
  }
}

async function generateFollowUps() {
  if (!latestAnalysis) return setStatus("Run the first analysis before follow-up questions.");

  setDeeperLoading(true);
  try {
    const response = await geminiJson(buildFollowUpPrompt(), 0.6);
    latestFollowUps = normalizeList(response.questions);
    renderFollowUps(latestFollowUps);
    setStatus("Follow-up questions ready.");
  } catch (error) {
    setStatus(getReadableError(error));
  } finally {
    setDeeperLoading(false);
  }
}

async function analyzeDeeper() {
  if (!latestFollowUps) return setStatus("Generate follow-up questions first.");
  const answers = getFollowUpAnswers();
  if (answers.some((answer) => !answer)) return setStatus("Answer all three questions first.");

  setDeeperLoading(true);
  try {
    const response = await geminiJson(buildDeeperPrompt(answers), 0.55);
    const deeper = normalizeDeeper(response);
    latestSpokenText = deeper.summary;
    renderDeeper(deeper);
    setStatus("Deeper analysis complete.");
  } catch (error) {
    setStatus(getReadableError(error));
  } finally {
    setDeeperLoading(false);
  }
}

async function rewritePitch() {
  if (!latestFollowUps) return setStatus("Generate and answer follow-up questions first.");
  const answers = getFollowUpAnswers();
  if (answers.some((answer) => !answer)) return setStatus("Answer all three questions first.");

  setDeeperLoading(true);
  try {
    const rewrite = await geminiJson(buildRewritePrompt(answers), 0.65);
    el.shortPitch.textContent = String(rewrite.shortPitch || "").trim();
    el.longPitch.textContent = String(rewrite.longPitch || "").trim();
    el.rewriteResults.classList.remove("hidden");
    setStatus("Pitch rewrite ready.");
  } catch (error) {
    setStatus(getReadableError(error));
  } finally {
    setDeeperLoading(false);
  }
}

async function speakText(text) {
  const spokenText = String(text || "").trim();
  if (!spokenText) return setStatus("There is nothing to speak yet.");

  if (!el.elevenLabsKey.value.trim()) {
    browserSpeak(spokenText);
    setStatus("Using browser speech because ElevenLabs is not configured.");
    return;
  }

  try {
    setStatus("Generating ElevenLabs audio...");
    const audioUrl = await elevenLabsAudio(spokenText);
    await new Audio(audioUrl).play();
    setStatus("Playing voice feedback.");
  } catch (error) {
    browserSpeak(spokenText);
    setStatus(`${getReadableError(error)} Browser speech fallback started.`);
  }
}

async function geminiJson(prompt, temperature) {
  const model = el.geminiModel.value;
  const endpoint = `https://generativelanguage.googleapis.com/v1beta/models/${encodeURIComponent(model)}:generateContent`;
  const response = await fetch(endpoint, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      "x-goog-api-key": el.geminiKey.value.trim(),
    },
    body: JSON.stringify({
      contents: [{ parts: [{ text: prompt }] }],
      generationConfig: {
        temperature,
        responseMimeType: "application/json",
      },
    }),
  });

  if (!response.ok) {
    throw new Error(await response.text());
  }

  const data = await response.json();
  const text = data.candidates?.[0]?.content?.parts?.[0]?.text;
  if (!text) throw new Error("Gemini returned an empty response.");
  return JSON.parse(text);
}

async function elevenLabsAudio(text) {
  const voiceId = el.voiceId.value.trim() || DEFAULT_VOICE_ID;
  const endpoint = `https://api.elevenlabs.io/v1/text-to-speech/${encodeURIComponent(voiceId)}`;
  const response = await fetch(endpoint, {
    method: "POST",
    headers: {
      Accept: "audio/mpeg",
      "Content-Type": "application/json",
      "xi-api-key": el.elevenLabsKey.value.trim(),
    },
    body: JSON.stringify({
      text,
      model_id: "eleven_multilingual_v2",
      voice_settings: {
        stability: 0.46,
        similarity_boost: 0.82,
      },
    }),
  });

  if (!response.ok) {
    throw new Error(await response.text());
  }

  return URL.createObjectURL(await response.blob());
}

function buildAnalysisPrompt(pitch) {
  return `
You are a startup pitch coach.

Persona:
${personaText()}

Startup stage:
${el.startupStage.value}

Pitch:
${pitch}

Return valid JSON only:
{
  "innovationScore": number,
  "marketDemandScore": number,
  "executionDifficultyScore": number,
  "overallScore": number,
  "verdict": "string",
  "strengths": ["string", "string", "string"],
  "weaknesses": ["string", "string", "string"],
  "suggestions": ["string", "string", "string"],
  "summary": "string"
}

Rules:
- Scores must be 1 to 10.
- Overall score must use one decimal place.
- Verdict must be under 10 words.
- Summary must be 70 to 120 words and sound natural when spoken.
- Be realistic, direct, and useful.
  `.trim();
}

function buildFollowUpPrompt() {
  return `
You are continuing a startup pitch coaching session.

Persona:
${personaText()}

Pitch:
${latestPitch}

First analysis:
${JSON.stringify(latestAnalysis, null, 2)}

Return valid JSON only:
{
  "questions": ["string", "string", "string"]
}

Ask exactly three sharp investor follow-up questions. Each question must be under 24 words.
  `.trim();
}

function buildDeeperPrompt(answers) {
  return `
You are running a second investor coaching round.

Persona:
${personaText()}

Pitch:
${latestPitch}

First analysis:
${JSON.stringify(latestAnalysis, null, 2)}

Follow-up answers:
1. ${latestFollowUps[0]}
Answer: ${answers[0]}
2. ${latestFollowUps[1]}
Answer: ${answers[1]}
3. ${latestFollowUps[2]}
Answer: ${answers[2]}

Return valid JSON only:
{
  "verdict": "string",
  "summary": "string",
  "biggestRisk": ["string", "string", "string"],
  "goToMarketMoves": ["string", "string", "string"],
  "nextMoves": ["string", "string", "string"]
}

Make the verdict under 10 words. Make the summary 80 to 130 words.
  `.trim();
}

function buildRewritePrompt(answers) {
  return `
Rewrite this startup pitch using the founder's follow-up answers.

Original pitch:
${latestPitch}

Follow-up answers:
${answers.map((answer, index) => `${index + 1}. ${answer}`).join("\n")}

Return valid JSON only:
{
  "shortPitch": "string",
  "longPitch": "string"
}

The short pitch should be about 30 seconds. The long pitch should be about 60 seconds.
  `.trim();
}

function personaText() {
  const personas = {
    supportive: "Warm, practical, encouraging, and honest about risks.",
    yc: "Sharp, direct, market-focused, and obsessed with founder velocity.",
    shark: "Blunt, skeptical, and focused on money, moat, and proof.",
    google: "Product-minded, strategic, and focused on scalable differentiation.",
  };
  return personas[el.investorMode.value] || personas.supportive;
}

function normalizeAnalysis(raw) {
  return {
    innovationScore: clampScore(raw.innovationScore),
    marketDemandScore: clampScore(raw.marketDemandScore),
    executionDifficultyScore: clampScore(raw.executionDifficultyScore),
    overallScore: clampNumber(Number(raw.overallScore), 1, 10).toFixed(1),
    verdict: String(raw.verdict || "Needs sharper proof").trim(),
    strengths: normalizeList(raw.strengths),
    weaknesses: normalizeList(raw.weaknesses),
    suggestions: normalizeList(raw.suggestions),
    summary: String(raw.summary || "").trim(),
  };
}

function normalizeDeeper(raw) {
  return {
    verdict: String(raw.verdict || "Promising, but not proven").trim(),
    summary: String(raw.summary || "").trim(),
    biggestRisk: normalizeList(raw.biggestRisk),
    goToMarketMoves: normalizeList(raw.goToMarketMoves),
    nextMoves: normalizeList(raw.nextMoves),
  };
}

function normalizeList(value) {
  if (!Array.isArray(value)) return ["No feedback returned."];
  return value.map((item) => String(item).trim()).filter(Boolean).slice(0, 3);
}

function clampScore(value) {
  return Math.round(clampNumber(Number(value), 1, 10));
}

function clampNumber(value, min, max) {
  if (Number.isNaN(value)) return min;
  return Math.min(max, Math.max(min, value));
}

function renderAnalysis(analysis) {
  el.innovationScore.textContent = `${analysis.innovationScore}/10`;
  el.marketScore.textContent = `${analysis.marketDemandScore}/10`;
  el.executionScore.textContent = `${analysis.executionDifficultyScore}/10`;
  el.overallScore.textContent = `${analysis.overallScore}/10`;
  el.verdictText.textContent = analysis.verdict;
  el.coachSummary.textContent = analysis.summary;
  renderList(el.strengthsList, analysis.strengths);
  renderList(el.weaknessesList, analysis.weaknesses);
  renderList(el.suggestionsList, analysis.suggestions);
  el.emptyState.classList.add("hidden");
  el.results.classList.remove("hidden");
  resetDeeperUi();
}

function renderFollowUps(questions) {
  el.followUpQuestionOne.textContent = questions[0] || "What proof do you have?";
  el.followUpQuestionTwo.textContent = questions[1] || "Who pays first?";
  el.followUpQuestionThree.textContent = questions[2] || "Why will you win?";
  el.followUpAnswerOne.value = "";
  el.followUpAnswerTwo.value = "";
  el.followUpAnswerThree.value = "";
  el.followUpQuestionsSection.classList.remove("hidden");
  el.deeperResults.classList.add("hidden");
  el.rewriteResults.classList.add("hidden");
}

function renderDeeper(deeper) {
  el.deeperVerdict.textContent = deeper.verdict;
  el.deeperSummary.textContent = deeper.summary;
  renderList(el.riskList, deeper.biggestRisk);
  renderList(el.gtmList, deeper.goToMarketMoves);
  renderList(el.nextMovesList, deeper.nextMoves);
  el.deeperResults.classList.remove("hidden");
}

function renderList(target, items) {
  target.innerHTML = "";
  items.forEach((item) => {
    const li = document.createElement("li");
    li.textContent = item;
    target.appendChild(li);
  });
}

function getFollowUpAnswers() {
  return [
    el.followUpAnswerOne.value.trim(),
    el.followUpAnswerTwo.value.trim(),
    el.followUpAnswerThree.value.trim(),
  ];
}

function resetDeeperUi() {
  el.followUpQuestionsSection.classList.add("hidden");
  el.deeperResults.classList.add("hidden");
  el.rewriteResults.classList.add("hidden");
}

function showPrimaryLoading(isLoading) {
  el.loadingState.classList.toggle("hidden", !isLoading);
  el.analyzeButton.disabled = isLoading;
  if (isLoading) {
    el.emptyState.classList.add("hidden");
    el.results.classList.add("hidden");
  }
}

function setDeeperLoading(isLoading) {
  el.deeperLoadingState.classList.toggle("hidden", !isLoading);
  el.generateFollowUpsButton.disabled = isLoading;
  el.analyzeDeeperButton.disabled = isLoading;
  el.rewritePitchButton.disabled = isLoading;
}

function browserSpeak(text) {
  if (!("speechSynthesis" in window)) return;
  window.speechSynthesis.cancel();
  const utterance = new SpeechSynthesisUtterance(text);
  utterance.lang = "en-US";
  utterance.rate = 1;
  window.speechSynthesis.speak(utterance);
}

function setStatus(message) {
  el.recordingStatus.textContent = message;
}

function getReadableError(error) {
  const message = String(error?.message || error || "Something went wrong.");
  if (message.includes("API_KEY_INVALID")) return "The Gemini API key looks invalid.";
  if (message.includes("PERMISSION_DENIED")) return "This API key does not have permission for that request.";
  if (message.includes("NOT_FOUND")) return "That Gemini model is unavailable for this key. Try another model in Setup.";
  if (message.includes("quota")) return "The API quota or billing limit was hit.";
  return message.length > 220 ? `${message.slice(0, 220)}...` : message;
}
