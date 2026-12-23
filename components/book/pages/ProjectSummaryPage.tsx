import { logoFor, logoForLink } from "@/lib/logos";
import type { Page } from "@/types/book";
import { Logo } from "./Logo";
import { PageHeading, PageLink, Paragraphs, type HeadingLevel } from "./PageFrame";

export function ProjectSummaryPage({ page, level = 3 }: { page: Extract<Page, { kind: "project-summary" }>; level?: HeadingLevel }) {
  return (
    <div className="text-[1.05rem] leading-relaxed">
      <PageHeading level={level} className="font-heading text-2xl leading-tight font-semibold sm:text-3xl">{page.title}</PageHeading>
      {page.year && <p className="mt-1 font-heading text-lg text-ink-faded italic">{page.year}</p>}

      <div className="mt-4">
        <Paragraphs text={page.summary} />
      </div>

      {page.stack.length > 0 && (
        <ul aria-label="Built with" className="mt-5 flex flex-wrap gap-1.5">
          {page.stack.map((tech) => {
            const logo = logoFor(tech);
            return (
              <li
                key={tech}
                className="flex items-center gap-1.5 rounded-sm border border-ink-faded/40 px-1.5 py-0.5 font-mono text-xs text-ink-faded"
              >
                {logo && <Logo src={logo} className="size-4" />}
                {tech}
              </li>
            );
          })}
        </ul>
      )}

      {page.links && page.links.length > 0 && (
        <ul className="mt-5 flex flex-wrap gap-x-5 gap-y-1">
          {page.links.map((link) => {
            const logo = logoForLink(link.href);
            return (
              <li key={link.href} className="flex items-center gap-2">
                {logo && <Logo src={logo} />}
                <PageLink href={link.href}>{link.label}</PageLink>
              </li>
            );
          })}
        </ul>
      )}
    </div>
  );
}
