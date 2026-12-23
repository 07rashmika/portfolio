/**
 * A small logo beside its name. Decorative: the name is always there as text.
 * A plain <img>, because next/image has nothing to optimise in an SVG.
 */
export function Logo({ src, className = "size-5" }: { src: string; className?: string }) {
  return (
    // eslint-disable-next-line @next/next/no-img-element
    <img src={src} alt="" width={20} height={20} loading="lazy" draggable={false} className={`shrink-0 object-contain ${className}`} />
  );
}

/** What stands in front of a list entry: its logo if it has one, otherwise a printed ornament. */
export function Bullet({ logo }: { logo?: string }) {
  return (
    <span aria-hidden className="flex h-[1.625em] w-5 shrink-0 items-center justify-center text-brass">
      {logo ? <Logo src={logo} /> : "❧"}
    </span>
  );
}
