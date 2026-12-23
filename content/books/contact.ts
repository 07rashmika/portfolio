import type { Book } from "@/types/book";

export const contact: Book = {
  id: "contact",
  title: "Contact",
  subtitle: "Send a letter",
  spineColor: "red",
  height: 0.92,
  chapters: [
    {
      id: "get-in-touch",
      title: "Get in Touch",
      pages: [
        {
          kind: "contact",
          heading: "Get in touch",
          email: "rashmikadesilva07@gmail.com",
          links: [
            { label: "GitHub", href: "https://github.com/07rashmika" },
            { label: "LinkedIn", href: "https://www.linkedin.com/in/rashmika-de-silva-a361611b1/" },
          ],
        },
      ],
    },
  ],
};
