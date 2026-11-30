const audio = new Audio();
const audioCtx = new (window.AudioContext || window.webkitAudioContext)();
const source = audioCtx.createMediaElementSource(audio);
const analyser = audioCtx.createAnalyser();
analyser.fftSize = 256;
source.connect(analyser);
analyser.connect(audioCtx.destination);

const els = {
  loadBtn: document.getElementById("loadBtn"),
  fileInput: document.getElementById("fileInput"),
  artwork: document.getElementById("artwork"),
  artIcon: document.getElementById("artIcon"),
  trackTitle: document.getElementById("trackTitle"),
  trackArtist: document.getElementById("trackArtist"),
  visualizer: document.getElementById("visualizer"),
  seekBar: document.getElementById("seekBar"),
  currentTime: document.getElementById("currentTime"),
  duration: document.getElementById("duration"),
  playBtn: document.getElementById("playBtn"),
  prevBtn: document.getElementById("prevBtn"),
  nextBtn: document.getElementById("nextBtn"),
  shuffleBtn: document.getElementById("shuffleBtn"),
  repeatBtn: document.getElementById("repeatBtn"),
  volumeBar: document.getElementById("volumeBar"),
  playlist: document.getElementById("playlist"),
  emptyMsg: document.getElementById("emptyMsg"),
};

const tracks = [];
let currentIndex = -1;
let shuffle = false;
let repeat = false;
let isSeeking = false;

const DEMO_TRACKS = [
  { title: "Nuit Étoilée", url: "musiques/nuit_etoilee.wav" },
  { title: "Chiptune Hero", url: "musiques/chiptune_hero.wav" },
  { title: "Pluie d'Été", url: "musiques/pluie_dete.wav" },
  { title: "Turbo Synth", url: "musiques/turbo_synth.wav" },
  { title: "Berceuse", url: "musiques/berceuse.wav" },
  { title: "Beat Urbain", url: "musiques/beat_urbain.wav" },
  { title: "Valse Lumière", url: "musiques/valse_lumiere.wav" },
  { title: "Marche des Héros", url: "musiques/marche_des_heros.wav" },
  { title: "Néon Disco", url: "musiques/neon_disco.wav" },
  { title: "Aventure Électro", url: "musiques/aventure_electro.wav" },
  { title: "Rêve de Minuit", url: "musiques/reve_de_minuit.wav" },
];

function loadDemoTracks() {
  let pending = DEMO_TRACKS.length;
  const settle = () => {
    if (--pending === 0 && currentIndex === -1 && tracks.length) {
      currentIndex = 0;
      renderPlaylist();
    }
  };
  DEMO_TRACKS.forEach((d) => {
    const probe = new Audio();
    probe.preload = "metadata";
    probe.addEventListener("loadedmetadata", () => {
      tracks.push({ title: d.title, artist: "Démo intégrée", url: d.url });
      renderPlaylist();
      settle();
    });
    probe.addEventListener("error", settle);
    probe.src = d.url;
  });
}

const fmt = (s) => {
  if (!isFinite(s)) return "0:00";
  const m = Math.floor(s / 60);
  const sec = Math.floor(s % 60).toString().padStart(2, "0");
  return `${m}:${sec}`;
};

function renderPlaylist() {
  els.playlist.innerHTML = "";
  tracks.forEach((t, i) => {
    const li = document.createElement("li");
    if (i === currentIndex) li.classList.add("current");

    const idx = document.createElement("span");
    idx.className = "idx";
    idx.textContent = i + 1;

    const name = document.createElement("span");
    name.className = "name";
    name.textContent = t.title;

    const del = document.createElement("button");
    del.className = "remove";
    del.title = "Retirer";
    del.textContent = "✕";
    del.addEventListener("click", (e) => {
      e.stopPropagation();
      removeTrack(i);
    });

    li.append(idx, name, del);
    li.addEventListener("click", () => playIndex(i));
    els.playlist.appendChild(li);
  });
  els.emptyMsg.style.display = tracks.length ? "none" : "block";
}

function loadFiles(files) {
  for (const file of files) {
    tracks.push({
      title: file.name.replace(/\.[^.]+$/, ""),
      artist: file.name,
      url: URL.createObjectURL(file),
    });
  }
  renderPlaylist();
  if (currentIndex === -1 && tracks.length) playIndex(0);
}

function removeTrack(i) {
  const wasCurrent = i === currentIndex;
  if (tracks[i].url.startsWith("blob:")) URL.revokeObjectURL(tracks[i].url);
  tracks.splice(i, 1);
  if (wasCurrent) {
    audio.pause();
    if (tracks.length) playIndex(Math.min(i, tracks.length - 1));
    else resetPlayer();
  } else if (i < currentIndex) {
    currentIndex--;
  }
  renderPlaylist();
}

function resetPlayer() {
  currentIndex = -1;
  audio.src = "";
  els.trackTitle.textContent = "Aucune musique chargée";
  els.trackArtist.textContent = "Ajoute des fichiers audio pour commencer";
  els.artIcon.textContent = "🎧";
  els.artwork.classList.remove("spin");
  els.playBtn.textContent = "▶️";
  renderPlaylist();
}

async function playIndex(i) {
  if (i < 0 || i >= tracks.length) return;
  currentIndex = i;
  audio.src = tracks[i].url;
  els.trackTitle.textContent = tracks[i].title;
  els.trackArtist.textContent = tracks[i].artist || "Fichier local";
  els.artIcon.textContent = "🎶";
  renderPlaylist();
  if (audioCtx.state === "suspended") await audioCtx.resume();
  try {
    await audio.play();
    els.playBtn.textContent = "⏸️";
    els.artwork.classList.add("spin");
  } catch {
    els.playBtn.textContent = "▶️";
  }
}

function togglePlay() {
  if (!tracks.length) return;
  if (audio.paused) {
    if (audioCtx.state === "suspended") audioCtx.resume();
    audio.play();
    els.playBtn.textContent = "⏸️";
    els.artwork.classList.add("spin");
  } else {
    audio.pause();
    els.playBtn.textContent = "▶️";
    els.artwork.classList.remove("spin");
  }
}

function next() {
  if (!tracks.length) return;
  if (shuffle && tracks.length > 1) {
    let i;
    do { i = Math.floor(Math.random() * tracks.length); } while (i === currentIndex);
    playIndex(i);
  } else if (currentIndex + 1 < tracks.length) {
    playIndex(currentIndex + 1);
  } else {
    playIndex(0);
  }
}

function prev() {
  if (!tracks.length) return;
  if (audio.currentTime > 3) {
    audio.currentTime = 0;
  } else {
    playIndex(currentIndex > 0 ? currentIndex - 1 : tracks.length - 1);
  }
}

els.loadBtn.addEventListener("click", () => els.fileInput.click());
els.fileInput.addEventListener("change", () => {
  loadFiles(els.fileInput.files);
  els.fileInput.value = "";
});
els.playBtn.addEventListener("click", togglePlay);
els.nextBtn.addEventListener("click", next);
els.prevBtn.addEventListener("click", prev);
els.shuffleBtn.addEventListener("click", () => {
  shuffle = !shuffle;
  els.shuffleBtn.classList.toggle("active", shuffle);
});
els.repeatBtn.addEventListener("click", () => {
  repeat = !repeat;
  els.repeatBtn.classList.toggle("active", repeat);
});

audio.addEventListener("timeupdate", () => {
  if (isSeeking) return;
  els.currentTime.textContent = fmt(audio.currentTime);
  if (audio.duration) {
    els.seekBar.value = (audio.currentTime / audio.duration) * 100;
    els.duration.textContent = fmt(audio.duration);
  }
});

audio.addEventListener("ended", () => {
  if (repeat) playIndex(currentIndex);
  else next();
});

audio.addEventListener("play", () => {
  els.playBtn.textContent = "⏸️";
  els.artwork.classList.add("spin");
});
audio.addEventListener("pause", () => {
  els.playBtn.textContent = "▶️";
  els.artwork.classList.remove("spin");
});

els.seekBar.addEventListener("input", () => {
  isSeeking = true;
  els.currentTime.textContent = fmt((els.seekBar.value / 100) * (audio.duration || 0));
});
els.seekBar.addEventListener("change", () => {
  if (audio.duration) audio.currentTime = (els.seekBar.value / 100) * audio.duration;
  isSeeking = false;
});

els.volumeBar.addEventListener("input", () => {
  audio.volume = els.volumeBar.value / 100;
});
audio.volume = 0.8;

document.addEventListener("keydown", (e) => {
  if (e.target.tagName === "INPUT" && e.target.type !== "range") return;
  switch (e.code) {
    case "Space":
      e.preventDefault();
      togglePlay();
      break;
    case "ArrowRight":
      audio.currentTime = Math.min(audio.currentTime + 5, audio.duration || 0);
      break;
    case "ArrowLeft":
      audio.currentTime = Math.max(audio.currentTime - 5, 0);
      break;
    case "KeyN":
      next();
      break;
    case "KeyP":
      prev();
      break;
  }
});

loadDemoTracks();

const canvas = els.visualizer;
const ctx2d = canvas.getContext("2d");
const data = new Uint8Array(analyser.frequencyBinCount);

function draw() {
  requestAnimationFrame(draw);
  const w = (canvas.width = canvas.clientWidth * devicePixelRatio);
  const h = (canvas.height = canvas.clientHeight * devicePixelRatio);
  analyser.getByteFrequencyData(data);
  ctx2d.clearRect(0, 0, w, h);

  const bars = 48;
  const step = Math.floor(data.length / bars);
  const barW = w / bars;
  for (let i = 0; i < bars; i++) {
    let sum = 0;
    for (let j = 0; j < step; j++) sum += data[i * step + j];
    const v = sum / step / 255;
    const bh = Math.max(2, v * h * 0.9);
    const grad = ctx2d.createLinearGradient(0, h, 0, h - bh);
    grad.addColorStop(0, "#38d1c4");
    grad.addColorStop(1, "#7c5cff");
    ctx2d.fillStyle = grad;
    ctx2d.fillRect(i * barW + barW * 0.15, h - bh, barW * 0.7, bh);
  }
}
draw();
