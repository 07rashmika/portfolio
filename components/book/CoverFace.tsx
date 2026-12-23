import type { Book } from "@/types/book";

export const coverImage = (book: Book) => `/images/shelf/cover-${book.spineColor}.webp`;

/** The front cover: rendered leather with a gold-tooled frame, and the title and subtitle as real text. Fills its parent. */
export function CoverFace({ book }: { book: Book }) {
  return (
    <div
      className="cover-face absolute inset-0 overflow-hidden rounded-r-md"
      style={{ backgroundColor: `var(--spine-${book.spineColor})`, backgroundImage: `url(${coverImage(book)})` }}
    >
      {/* the frame sits right of the hinge, so the text is centred on the frame, not the cover */}
      <div className="relative flex h-full flex-col items-center justify-center pr-[17%] pl-[23%] text-center">
        <span aria-hidden className="cover-ornament foil">
          ❦
        </span>
        <h2 className="cover-title foil mt-[6%] font-display tracking-[0.08em]">{book.title}</h2>
        <span aria-hidden className="mt-[5%] h-px w-1/3 bg-brass-bright/70" />
        {book.subtitle && <p className="cover-subtitle foil mt-[5%] font-heading italic">{book.subtitle}</p>}
      </div>
    </div>
  );
}
