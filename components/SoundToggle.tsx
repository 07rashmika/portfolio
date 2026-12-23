"use client";

import { useSyncExternalStore } from "react";
import { playSound, setSoundEnabled, soundEnabled, subscribeToSound } from "@/lib/sound";

/** Turns the book sounds on or off. Shown on the shelf, and again on the open book (which covers the page). */
export function SoundToggle() {
  const on = useSyncExternalStore(subscribeToSound, soundEnabled, () => true);

  return (
    <button
      type="button"
      aria-label="Sound effects"
      aria-pressed={on}
      title={on ? "Mute sounds" : "Turn sounds on"}
      onClick={() => {
        setSoundEnabled(!on);
        if (!on) playSound("flip"); // let them hear what they've turned on
      }}
      className="absolute top-3 left-4 z-10 grid size-10 cursor-pointer place-items-center rounded-full border border-brass/50 bg-wood-darkest/85 text-brass-bright transition-colors hover:border-brass hover:text-paper"
    >
      <svg
        aria-hidden
        viewBox="0 0 24 24"
        className="size-5"
        fill="none"
        stroke="currentColor"
        strokeWidth="1.6"
        strokeLinecap="round"
        strokeLinejoin="round"
      >
        <path d="M4 9.5v5h3.5L12 18.5v-13L7.5 9.5Z" fill="currentColor" />
        {on ? <path d="M15.5 9a4.2 4.2 0 0 1 0 6M18 6.5a7.8 7.8 0 0 1 0 11" /> : <path d="m16 9.5 5 5m0-5-5 5" />}
      </svg>
    </button>
  );
}
