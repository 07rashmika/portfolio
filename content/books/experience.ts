import type { Book } from "@/types/book";

// TODO: replace the placeholder roles with your own, one chapter per role.
export const experience: Book = {
  id: "experience",
  title: "Experience",
  subtitle: "Where I've worked",
  spineColor: "navy",
  height: 0.95,
  chapters: [
    {
      id: "applantics",
      title: "Applantics PVT Ltd",
      pages: [
        {
          kind: "text",
          heading: "Intern",
          body: "I completed an internship at Applantics PVT Ltd.",
        },
      ],
    },
  ],
};
