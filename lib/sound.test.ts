import { existsSync } from "node:fs";
import { describe, expect, it } from "vitest";
import { soundFiles } from "./sound";

describe("sounds", () => {
  it.each(Object.values(soundFiles).flat())("has a file for %s", (name) => {
    expect(existsSync(`public/sounds/${name}.mp3`)).toBe(true);
  });
});
