import type { Book, SpineColor } from "@/types/book";

// Gold barely shows on these leathers, so their titles are stamped in a paler foil.
const PALE: SpineColor[] = ["tan", "ochre"];

/**
 * The spine artwork: a rendered leather binding with the title stamped on it as real text.
 * Sized in container units, so it looks the same on the shelf and on the full-size flying book.
 * The parent sets the size and the spine colour (shown until the picture has loaded).
 */
export function SpineFace({ book }: { book: Book }) {
  return (
    <span
      className="spine-face absolute inset-0 overflow-hidden rounded-[2px]"
      style={{ backgroundImage: `url(/images/shelf/spine-${book.spineColor}.webp)` }}
    >
      <span className={`spine-title font-display ${PALE.includes(book.spineColor) ? "spine-title-pale" : ""}`}>{book.title}</span>
    </span>
  );
}
