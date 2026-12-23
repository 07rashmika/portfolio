// Book sounds. Nothing is downloaded until a book is about to be opened, and nothing plays until
// the visitor has clicked or pressed a key (browsers don't allow it before then).

export const soundFiles = {
  take: ["take"], // a book slides off the shelf
  open: ["open"],
  flip: ["flip-1", "flip-2", "flip-3"], // one is picked at random for each page
  close: ["close"],
  place: ["place"], // the book lands back on the shelf
} as const;

export type Sound = keyof typeof soundFiles;

const VOLUME: Record<Sound, number> = { take: 0.35, open: 0.6, flip: 0.5, close: 0.45, place: 0.35 };
const STORAGE_KEY = "bookshelf-sound";
const TOO_LATE = 0.25; // s; skip a sound that took this long to load rather than play it out of step

// ── On or off, remembered between visits ──

const listeners = new Set<() => void>();
let enabled: boolean | undefined; // read from storage the first time it's needed

export function soundEnabled(): boolean {
  if (enabled === undefined) {
    try {
      enabled = localStorage.getItem(STORAGE_KEY) !== "off";
    } catch {
      enabled = true; // storage can be blocked
    }
  }
  return enabled;
}

export function setSoundEnabled(on: boolean) {
  enabled = on;
  try {
    localStorage.setItem(STORAGE_KEY, on ? "on" : "off");
  } catch {
    // still applies until the page is closed
  }
  if (!on) silence();
  listeners.forEach((listener) => listener());
}

export function subscribeToSound(listener: () => void) {
  listeners.add(listener);
  return () => {
    listeners.delete(listener);
  };
}

// ── Playing ──

let context: AudioContext | undefined;
const files = new Map<string, Promise<ArrayBuffer>>();
const buffers = new Map<string, Promise<AudioBuffer>>();
const playing = new Set<AudioBufferSourceNode>();
const lastStart = new Map<Sound, number>();

function download(name: string) {
  let file = files.get(name);
  if (!file) {
    file = fetch(`/sounds/${name}.mp3`).then((response) => {
      if (!response.ok) throw new Error(`${name}.mp3: ${response.status}`);
      return response.arrayBuffer();
    });
    file.catch(() => files.delete(name)); // try again next time
    files.set(name, file);
  }
  return file;
}

function decode(audio: AudioContext, name: string) {
  let buffer = buffers.get(name);
  if (!buffer) {
    buffer = download(name).then((data) => audio.decodeAudioData(data));
    buffer.catch(() => buffers.delete(name));
    buffers.set(name, buffer);
  }
  return buffer;
}

function silence() {
  playing.forEach((source) => source.stop());
  playing.clear();
}

/** Fetches the sounds ahead of time, e.g. while the pointer is over a book. */
export function preloadSounds() {
  if (!soundEnabled()) return;
  Object.values(soundFiles)
    .flat()
    .forEach((name) => download(name).catch(() => {}));
}

/** Plays a sound, optionally `delay` seconds from now. Sound is an extra, so failures are ignored. */
export async function playSound(sound: Sound, { delay = 0, volume = 1 } = {}) {
  if (!soundEnabled() || !navigator.userActivation?.hasBeenActive) return;
  try {
    context ??= new AudioContext();
    if (context.state === "suspended") await context.resume();
    const audio = context;
    const start = audio.currentTime + delay;
    // React runs effects twice in development; don't play the same thing on top of itself.
    if (Math.abs(start - (lastStart.get(sound) ?? -1)) < 0.03) return;
    lastStart.set(sound, start);

    const names = soundFiles[sound];
    const buffer = await decode(audio, names[Math.floor(Math.random() * names.length)]);
    if (!soundEnabled() || audio.currentTime > start + TOO_LATE) return;

    const source = audio.createBufferSource();
    source.buffer = buffer;
    source.playbackRate.value = 0.94 + Math.random() * 0.12; // no two pages sound quite the same
    const gain = audio.createGain();
    gain.gain.value = VOLUME[sound] * volume;
    source.connect(gain).connect(audio.destination);
    source.onended = () => playing.delete(source);
    playing.add(source);
    source.start(Math.max(start, audio.currentTime));
  } catch {
    // no audio device, blocked, or offline
  }
}
