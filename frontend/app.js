const refs = {
  form: document.getElementById("translateForm"),
  sourceLanguage: document.getElementById("sourceLanguage"),
  targetLanguage: document.getElementById("targetLanguage"),
  audioFile: document.getElementById("audioFile"),
  transcriptHint: document.getElementById("transcriptHint"),
  asrEngine: document.getElementById("asrEngine"),
  translationEngine: document.getElementById("translationEngine"),
  ttsEngine: document.getElementById("ttsEngine"),
  recordButton: document.getElementById("recordButton"),
  stopRecordButton: document.getElementById("stopRecordButton"),
  recordingStatus: document.getElementById("recordingStatus"),
  runButton: document.getElementById("runButton"),
  demoButton: document.getElementById("demoButton"),
  clearJobsButton: document.getElementById("clearJobsButton"),
  jobHistory: document.getElementById("jobHistory"),
  healthStatus: document.getElementById("healthStatus"),
  engineRegistry: document.getElementById("engineRegistry"),
  statusTitle: document.getElementById("statusTitle"),
  jobId: document.getElementById("jobId"),
  transcriptOutput: document.getElementById("transcriptOutput"),
  translationOutput: document.getElementById("translationOutput"),
  ttsPlayer: document.getElementById("ttsPlayer"),
  audioDiagnosticsOutput: document.getElementById("audioDiagnosticsOutput"),
  latencyOutput: document.getElementById("latencyOutput"),
  warningOutput: document.getElementById("warningOutput"),
  sourceNodeLabel: document.getElementById("sourceNodeLabel"),
  targetNodeLabel: document.getElementById("targetNodeLabel"),
};

const state = {
  recorder: null,
  recordedChunks: [],
  recordedBlob: null,
};

function escapeHtml(value) {
  return String(value)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#039;");
}

function setBusy(isBusy) {
  refs.runButton.disabled = isBusy;
  refs.recordButton.disabled = isBusy;
  refs.form.classList.toggle("is-busy", isBusy);
  refs.statusTitle.textContent = isBusy ? "Translating voice" : "Ready";
}

function selectedOptionLabel(select) {
  return select.options[select.selectedIndex]?.textContent || select.value;
}

function syncLanguageBridge() {
  if (refs.sourceNodeLabel) refs.sourceNodeLabel.textContent = selectedOptionLabel(refs.sourceLanguage);
  if (refs.targetNodeLabel) refs.targetNodeLabel.textContent = selectedOptionLabel(refs.targetLanguage);
}

function renderRegistry(payload) {
  const engines = payload.engines?.active || {};
  const asr = engines.asr || {};
  const translation = engines.translation || {};
  const tts = engines.tts || {};
  refs.engineRegistry.innerHTML = `
    <div><dt>ASR</dt><dd>${escapeHtml(asr.selected_by_default || "-")}</dd></div>
    <div><dt>Translate</dt><dd>${escapeHtml(translation.selected_by_default || "-")}</dd></div>
    <div><dt>TTS</dt><dd>${escapeHtml(tts.selected_by_default || "-")}</dd></div>
  `;
}

function renderWarnings(warnings) {
  if (!warnings || warnings.length === 0) {
    refs.warningOutput.classList.add("muted");
    refs.warningOutput.innerHTML = "<li>No warnings.</li>";
    return;
  }
  refs.warningOutput.classList.remove("muted");
  refs.warningOutput.innerHTML = warnings.map((item) => `<li>${escapeHtml(item)}</li>`).join("");
}

function renderJobs(jobs) {
  refs.clearJobsButton.disabled = !jobs || jobs.length === 0;
  if (!jobs || jobs.length === 0) {
    refs.jobHistory.classList.add("muted");
    refs.jobHistory.innerHTML = "No runs yet.";
    return;
  }

  refs.jobHistory.classList.remove("muted");
  refs.jobHistory.innerHTML = jobs
    .map(
      (job) => `
        <button class="history-item" type="button" data-job-id="${escapeHtml(job.job_id)}">
          <strong>${escapeHtml(job.translation || job.transcript || job.status)}</strong>
          <span>${escapeHtml(job.source)} -> ${escapeHtml(job.target)} / ${escapeHtml(job.status)} / ${escapeHtml(job.latency_ms)} ms</span>
        </button>
      `,
    )
    .join("");
}

async function loadJobs() {
  try {
    const response = await fetch("/jobs?limit=8");
    const payload = await response.json();
    renderJobs(payload.jobs || []);
  } catch {
    renderJobs([]);
  }
}

async function clearJobs() {
  await fetch("/jobs", { method: "DELETE" });
  await loadJobs();
}

async function loadJob(jobId) {
  const response = await fetch(`/jobs/${encodeURIComponent(jobId)}`);
  const payload = await response.json();
  if (!response.ok) {
    throw new Error(payload.detail || "Job not found.");
  }
  renderResult(payload);
}

function renderMetrics(metrics) {
  if (!metrics || metrics.length === 0) {
    refs.latencyOutput.classList.add("muted");
    refs.latencyOutput.textContent = "No latency metrics reported.";
    return;
  }
  refs.latencyOutput.classList.remove("muted");
  const maxLatency = Math.max(...metrics.map((item) => Number(item.latency_ms) || 0), 1);
  refs.latencyOutput.innerHTML = metrics
    .map((item) => {
      const width = Math.max(4, Math.round(((Number(item.latency_ms) || 0) / maxLatency) * 100));
      return `
        <div class="metric-row">
          <strong>${escapeHtml(item.name)}</strong>
          <span class="metric-bar" style="width:${width}%"></span>
          <span>${escapeHtml(item.latency_ms)} ms</span>
        </div>
      `;
    })
    .join("");
}

function renderAudioDiagnostics(payload) {
  const audio = payload.input_audio;
  const preparation = payload.audio_preparation;
  const diagnostics = audio?.diagnostics;
  if (!audio || !diagnostics) {
    refs.audioDiagnosticsOutput.classList.add("muted");
    refs.audioDiagnosticsOutput.textContent = "No audio diagnostics reported.";
    return;
  }

  const chunks = diagnostics.chunks || [];
  const chunkPreview = chunks
    .slice(0, 6)
    .map(
      (chunk) => `
        <span class="${chunk.is_silent ? "chunk is-silent" : "chunk"}">
          ${escapeHtml(chunk.start_seconds)}-${escapeHtml(chunk.end_seconds)}s
        </span>
      `,
    )
    .join("");

  refs.audioDiagnosticsOutput.classList.remove("muted");
  const prepared = preparation?.trimmed_audio;
  const preparedBlock = prepared
    ? `
      <h4>ASR-ready audio</h4>
      <dl class="diagnostic-grid">
        <div><dt>Duration</dt><dd>${escapeHtml(prepared.duration_seconds)}s</dd></div>
        <div><dt>Sample rate</dt><dd>${escapeHtml(prepared.sample_rate)} Hz</dd></div>
        <div><dt>Chunk files</dt><dd>${escapeHtml(preparation.chunk_paths?.length || 0)}</dd></div>
      </dl>
    `
    : "";
  const artifactLinks = payload.artifact_urls
    ? `
      <div class="artifact-links">
        <a href="${escapeHtml(payload.artifact_urls.normalized)}" target="_blank" rel="noreferrer">Normalized WAV</a>
        <a href="${escapeHtml(payload.artifact_urls.trimmed)}" target="_blank" rel="noreferrer">Trimmed WAV</a>
      </div>
    `
    : "";

  refs.audioDiagnosticsOutput.innerHTML = `
    <h4>Original upload</h4>
    <dl class="diagnostic-grid">
      <div><dt>Duration</dt><dd>${escapeHtml(audio.duration_seconds)}s</dd></div>
      <div><dt>Sample rate</dt><dd>${escapeHtml(audio.sample_rate)} Hz</dd></div>
      <div><dt>Channels</dt><dd>${escapeHtml(audio.channels)}</dd></div>
      <div><dt>RMS</dt><dd>${escapeHtml(diagnostics.rms_amplitude)}</dd></div>
      <div><dt>dBFS</dt><dd>${escapeHtml(diagnostics.dbfs)}</dd></div>
      <div><dt>Silence</dt><dd>${escapeHtml(Math.round(diagnostics.silence_ratio * 100))}%</dd></div>
    </dl>
    <div class="chunk-strip">${chunkPreview || "No chunks."}</div>
    ${preparedBlock}
    ${artifactLinks}
  `;
}

function renderResult(payload) {
  refs.statusTitle.textContent = payload.status || "completed";
  refs.jobId.textContent = payload.job_id ? `Job ${payload.job_id}` : "No job";

  if (payload.asr?.text) {
    refs.transcriptOutput.classList.remove("muted");
    refs.transcriptOutput.textContent = payload.asr.text;
  } else {
    refs.transcriptOutput.classList.add("muted");
    refs.transcriptOutput.textContent = payload.error || "No transcript.";
  }

  if (payload.translation?.text) {
    refs.translationOutput.classList.remove("muted");
    refs.translationOutput.textContent = payload.translation.text;
  } else {
    refs.translationOutput.classList.add("muted");
    refs.translationOutput.textContent = "No translation.";
  }

  if (payload.tts?.audio_url) {
    refs.ttsPlayer.src = payload.tts.audio_url;
  } else {
    refs.ttsPlayer.removeAttribute("src");
  }

  renderAudioDiagnostics(payload);
  renderMetrics(payload.metrics);
  renderWarnings(payload.warnings);
}

async function runPipeline(event) {
  event.preventDefault();
  const selectedFile = refs.audioFile.files[0];
  const recordedFile = state.recordedBlob
    ? new File([state.recordedBlob], `recording.${recordingExtension()}`, { type: state.recordedBlob.type })
    : null;
  const audio = selectedFile || recordedFile;
  if (!audio) {
    refs.audioFile.focus();
    return;
  }

  const formData = new FormData();
  formData.append("audio", audio);
  formData.append("source_language", refs.sourceLanguage.value);
  formData.append("target_language", refs.targetLanguage.value);
  formData.append("transcript_hint", refs.transcriptHint.value);
  formData.append("voice", "baseline");
  formData.append("asr_engine", refs.asrEngine.value);
  formData.append("translation_engine", refs.translationEngine.value);
  formData.append("tts_engine", refs.ttsEngine.value);

  setBusy(true);
  try {
    const response = await fetch("/speech-to-speech", {
      method: "POST",
      body: formData,
    });
    const payload = await response.json();
    if (!response.ok) {
      throw new Error(payload.detail || `HTTP ${response.status}`);
    }
    renderResult(payload);
    await loadJobs();
  } catch (error) {
    refs.statusTitle.textContent = "Failed";
    refs.translationOutput.classList.add("muted");
    refs.translationOutput.textContent = error.message;
    renderWarnings([error.message]);
  } finally {
    setBusy(false);
  }
}

async function startRecording() {
  if (!navigator.mediaDevices?.getUserMedia || !window.MediaRecorder) {
    renderWarnings(["Browser recording is not available in this environment."]);
    return;
  }

  const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
  state.recordedChunks = [];
  state.recordedBlob = null;
  const mimeType = MediaRecorder.isTypeSupported("audio/webm") ? "audio/webm" : "";
  state.recorder = new MediaRecorder(stream, mimeType ? { mimeType } : undefined);
  state.recorder.addEventListener("dataavailable", (event) => {
    if (event.data.size > 0) state.recordedChunks.push(event.data);
  });
  state.recorder.addEventListener("stop", () => {
    state.recordedBlob = new Blob(state.recordedChunks, { type: state.recorder.mimeType || "audio/webm" });
    stream.getTracks().forEach((track) => track.stop());
    refs.recordingStatus.textContent = `Recorded ${Math.round(state.recordedBlob.size / 1024)} KB`;
    refs.recordButton.disabled = false;
    refs.stopRecordButton.disabled = true;
  });
  state.recorder.start();
  refs.audioFile.value = "";
  refs.recordingStatus.textContent = "Recording";
  refs.recordButton.disabled = true;
  refs.stopRecordButton.disabled = false;
}

function stopRecording() {
  if (state.recorder && state.recorder.state !== "inactive") {
    state.recorder.stop();
  }
}

function recordingExtension() {
  const type = state.recordedBlob?.type || "";
  if (type.includes("webm")) return "webm";
  if (type.includes("ogg")) return "ogg";
  return "webm";
}

async function boot() {
  refs.form.addEventListener("submit", runPipeline);
  refs.recordButton.addEventListener("click", () => {
    startRecording().catch((error) => renderWarnings([error.message]));
  });
  refs.stopRecordButton.addEventListener("click", stopRecording);
  refs.clearJobsButton.addEventListener("click", () => {
    clearJobs().catch((error) => renderWarnings([error.message]));
  });
  refs.jobHistory.addEventListener("click", (event) => {
    const button = event.target.closest("[data-job-id]");
    if (button) {
      loadJob(button.dataset.jobId).catch((error) => renderWarnings([error.message]));
    }
  });
  refs.audioFile.addEventListener("change", () => {
    if (refs.audioFile.files.length) {
      state.recordedBlob = null;
      refs.recordingStatus.textContent = "Idle";
    }
  });
  refs.demoButton.addEventListener("click", () => {
    refs.sourceLanguage.value = "vi";
    refs.targetLanguage.value = "en";
    refs.transcriptHint.value = "Xin chào, tôi muốn đặt một ly cà phê.";
    syncLanguageBridge();
  });
  refs.sourceLanguage.addEventListener("change", syncLanguageBridge);
  refs.targetLanguage.addEventListener("change", syncLanguageBridge);
  syncLanguageBridge();

  try {
    const [health, registry] = await Promise.all([fetch("/health"), fetch("/registry")]);
    const healthPayload = await health.json();
    refs.healthStatus.textContent = healthPayload.status === "ok" ? "Online" : "Degraded";
    renderRegistry(await registry.json());
    await loadJobs();
  } catch {
    refs.healthStatus.textContent = "Offline";
  }
}

boot();
