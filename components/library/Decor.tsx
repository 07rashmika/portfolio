import type { DecorKind } from "@/content/shelf";

/** Decorative shelf objects (rendered pictures, see art/README.md). Hidden from screen readers. */
export function Decor({ kind }: { kind: DecorKind }) {
  return (
    <li aria-hidden className={`decor decor-${kind}`}>
      <span className="decor-picture" />
      {kind === "candle" && <span className="candle-glow" />}
    </li>
  );
}
