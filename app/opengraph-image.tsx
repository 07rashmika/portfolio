import { readFile } from "node:fs/promises";
import { join } from "node:path";
import { ImageResponse } from "next/og";
import { books } from "@/content/books";
import { site } from "@/content/site";
import { FULL_BOOK_HEIGHT, spineWidth } from "@/lib/shelf";

// The preview shown when the site is shared: your name beside a small shelf of the real books.

export const alt = `${site.name}'s bookshelf portfolio`;
export const size = { width: 1200, height: 630 };
export const contentType = "image/png";

const BRASS = "#c29a4b";

const SHELF_WIDTH = 560;
// assets/og/shelf.jpg shows 0.504m of cabinet, and the tallest book is 0.24m (see art/render.py).
const PX_PER_METRE = SHELF_WIDTH / 0.504;
const SHELF_HEIGHT = Math.round(0.371 * PX_PER_METRE);
const TALLEST = 0.24 * PX_PER_METRE;

// Cached, so reading the files doesn't stop the image from being generated once at build time.
// Cached values must survive serialisation, so the files travel as base64 text.
async function loadFiles() {
  "use cache";
  const read = async (path: string) => (await readFile(join(process.cwd(), "assets", path))).toString("base64");
  const colours = [...new Set(books.map((book) => book.spineColor))];
  const [cinzel, cormorant, shelf, ...spines] = await Promise.all(
    [
      "fonts/Cinzel-SemiBold.ttf",
      "fonts/CormorantGaramond-MediumItalic.ttf",
      "og/shelf.jpg",
      ...colours.map((colour) => `og/spine-${colour}.jpg`),
    ].map(read),
  );
  return { cinzel, cormorant, shelf, spines: Object.fromEntries(colours.map((colour, i) => [colour, spines[i]])) };
}

const jpeg = (base64: string) => `data:image/jpeg;base64,${base64}`;

const toArrayBuffer = (base64: string) => {
  const bytes = Buffer.from(base64, "base64");
  return bytes.buffer.slice(bytes.byteOffset, bytes.byteOffset + bytes.byteLength) as ArrayBuffer;
};

export default async function Image() {
  const files = await loadFiles();

  return new ImageResponse(
    (
      <div
        style={{
          width: "100%",
          height: "100%",
          display: "flex",
          alignItems: "center",
          padding: "0 60px",
          gap: 60,
          backgroundColor: "#2b1a10",
          backgroundImage:
            "radial-gradient(ellipse at 15% 0%, rgba(255,217,160,0.16), transparent 60%), radial-gradient(ellipse at center, transparent 55%, rgba(0,0,0,0.5))",
        }}
      >
        {/* the shelf */}
        <div style={{ display: "flex", position: "relative", width: SHELF_WIDTH, height: SHELF_HEIGHT }}>
          <img alt="" src={jpeg(files.shelf)} width={SHELF_WIDTH} height={SHELF_HEIGHT} style={{ position: "absolute" }} />
          <div
            style={{
              display: "flex",
              position: "absolute",
              left: 0,
              right: 0,
              bottom: Math.round(0.027 * PX_PER_METRE),
              alignItems: "flex-end",
              justifyContent: "center",
              gap: 2,
            }}
          >
            {books.map((book) => (
              <img
                key={book.id}
                alt=""
                src={jpeg(files.spines[book.spineColor])}
                width={Math.round((spineWidth(book) / FULL_BOOK_HEIGHT) * TALLEST * 0.88)}
                height={Math.round(TALLEST * book.height)}
              />
            ))}
          </div>
        </div>

        {/* who */}
        <div style={{ display: "flex", flexDirection: "column", flex: 1 }}>
          <div style={{ display: "flex", fontFamily: "Cinzel", fontSize: 26, letterSpacing: 6, color: "#e4d4b0" }}>
            THE BOOKSHELF OF
          </div>
          <div
            style={{
              display: "flex",
              marginTop: 18,
              fontFamily: "Cinzel",
              fontSize: 68,
              lineHeight: 1.1,
              letterSpacing: 2,
              color: BRASS,
            }}
          >
            {site.name}
          </div>
          <div style={{ display: "flex", marginTop: 26, width: 140, height: 2, backgroundColor: BRASS }} />
          <div style={{ display: "flex", marginTop: 24, fontFamily: "Cormorant", fontSize: 40, color: "#e2c17a" }}>
            {site.role}
          </div>
        </div>
      </div>
    ),
    {
      ...size,
      fonts: [
        { name: "Cinzel", data: toArrayBuffer(files.cinzel), weight: 600, style: "normal" },
        { name: "Cormorant", data: toArrayBuffer(files.cormorant), weight: 500, style: "italic" },
      ],
    },
  );
}
