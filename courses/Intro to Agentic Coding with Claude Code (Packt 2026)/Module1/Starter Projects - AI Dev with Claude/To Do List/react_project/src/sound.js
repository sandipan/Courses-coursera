// Short two-note chime generated with the Web Audio API (no audio files needed).

let audioCtx = null;

// Browsers limit how many AudioContexts a page can create, so reuse one.
const getAudioContext = () => {
  if (!audioCtx) {
    const Ctx = window.AudioContext || window.webkitAudioContext;
    if (!Ctx) return null;
    audioCtx = new Ctx();
  }
  return audioCtx;
};

const playNote = (ctx, frequency, startTime, duration) => {
  const osc = ctx.createOscillator();
  const gain = ctx.createGain();

  osc.type = 'sine';
  osc.frequency.setValueAtTime(frequency, startTime);

  // Quick fade in and smooth fade out to avoid clicks.
  gain.gain.setValueAtTime(0.0001, startTime);
  gain.gain.exponentialRampToValueAtTime(0.2, startTime + 0.01);
  gain.gain.exponentialRampToValueAtTime(0.0001, startTime + duration);

  osc.connect(gain);
  gain.connect(ctx.destination);
  osc.start(startTime);
  osc.stop(startTime + duration);
};

export const playCompleteSound = () => {
  try {
    const ctx = getAudioContext();
    if (!ctx) return;
    // Contexts can start suspended until a user gesture; the click counts as one.
    if (ctx.state === 'suspended') ctx.resume();

    const now = ctx.currentTime;
    playNote(ctx, 880, now, 0.15);         // A5
    playNote(ctx, 1318.5, now + 0.1, 0.2); // E6
  } catch {
    // Sound is a nice-to-have; never let it break completing a task.
  }
};
