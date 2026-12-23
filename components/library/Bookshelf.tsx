import { shelves, type ShelfItem } from "@/content/shelf";
import { BookSpine } from "./BookSpine";
import { Decor } from "./Decor";

/**
 * The cabinet is a rendered picture (.cabinet in globals.css); the books and decorations stand on
 * top of it as separate elements. Everything is sized from --book-max-h, so they always line up.
 */
export function Bookshelf() {
  return (
    <section aria-label="Bookshelf" className="cabinet">
      {shelves.map((row, i) => (
        <ul key={i} className={`cabinet-row ${i === 0 ? "cabinet-row-upper" : "cabinet-row-lower"}`}>
          {row.map((item, j) => (
            <ShelfSlot key={item.type === "book" ? item.book.id : `${item.type}-${j}`} item={item} />
          ))}
        </ul>
      ))}
    </section>
  );
}

function ShelfSlot({ item }: { item: ShelfItem }) {
  switch (item.type) {
    case "book":
      return (
        <li className="relative flex shrink-0">
          <BookSpine book={item.book} lean={item.lean} />
        </li>
      );
    case "decor":
      return <Decor kind={item.kind} />;
    case "space":
      return <li aria-hidden className="flex-1" />;
  }
}
