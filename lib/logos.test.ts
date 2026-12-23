import { existsSync } from "node:fs";
import { describe, expect, it } from "vitest";
import { logoFiles, logoFor, logoForLink } from "./logos";

describe("logoFor", () => {
  it("finds a logo whatever the case", () => {
    expect(logoFor("Next.js")).toBe("/images/logos/nextjs.svg");
    expect(logoFor("typescript")).toBe("/images/logos/typescript.svg");
  });

  it("matches one part of an item separated by dots", () => {
    expect(logoFor("Machine Learning · Coursera · 2025")).toBe("/images/logos/coursera.svg");
  });

  it("ignores sentences that only mention a technology, and unknown names", () => {
    expect(logoFor("Built the front end in React")).toBeUndefined();
    expect(logoFor("Something else")).toBeUndefined();
  });

  it.each(logoFiles)("has a file for %s", (file) => {
    expect(existsSync(`public/images/logos/${file}.svg`)).toBe(true);
  });
});

describe("logoForLink", () => {
  it("goes by the website, with or without www", () => {
    expect(logoForLink("https://www.linkedin.com/in/someone")).toBe("/images/logos/linkedin.svg");
    expect(logoForLink("https://github.com/someone/repo")).toBe("/images/logos/github.svg");
  });

  it("handles email, unknown sites and relative links", () => {
    expect(logoForLink("mailto:a@example.com")).toBe("/images/logos/email.svg");
    expect(logoForLink("https://notgithub.com")).toBeUndefined();
    expect(logoForLink("/cv.pdf")).toBeUndefined();
  });
});
