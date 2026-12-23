// Logos for technologies and websites, by the name used in the content files.
// Files are in public/images/logos/. To add one, put its SVG there and add a line here.

const FILES: Record<string, string[]> = {
  // languages
  typescript: ["TypeScript", "TS"],
  javascript: ["JavaScript", "JS"],
  python: ["Python"],
  java: ["Java"],
  kotlin: ["Kotlin"],
  swift: ["Swift"],
  dart: ["Dart"],
  c: ["C"],
  cplusplus: ["C++"],
  csharp: ["C#"],
  go: ["Go", "Golang"],
  rust: ["Rust"],
  php: ["PHP"],
  ruby: ["Ruby"],
  r: ["R"],
  html5: ["HTML", "HTML5"],
  css3: ["CSS", "CSS3"],
  sass: ["Sass", "SCSS"],
  bash: ["Bash", "Shell"],
  graphql: ["GraphQL"],
  // frameworks and libraries
  react: ["React", "React.js", "React Native"],
  nextjs: ["Next.js", "NextJS"],
  nodejs: ["Node.js", "NodeJS", "Node"],
  express: ["Express", "Express.js"],
  nestjs: ["NestJS", "Nest.js"],
  vuejs: ["Vue", "Vue.js"],
  nuxt: ["Nuxt", "Nuxt.js"],
  angular: ["Angular"],
  svelte: ["Svelte", "SvelteKit"],
  tailwindcss: ["Tailwind CSS", "Tailwind"],
  bootstrap: ["Bootstrap"],
  materialui: ["Material UI", "MUI"],
  redux: ["Redux", "Redux Toolkit"],
  threejs: ["Three.js"],
  vitejs: ["Vite"],
  fastapi: ["FastAPI"],
  django: ["Django"],
  flask: ["Flask"],
  spring: ["Spring", "Spring Boot"],
  laravel: ["Laravel"],
  dotnetcore: [".NET", ".NET Core"],
  flutter: ["Flutter"],
  android: ["Android"],
  tensorflow: ["TensorFlow"],
  pytorch: ["PyTorch"],
  pandas: ["pandas"],
  numpy: ["NumPy"],
  opencv: ["OpenCV"],
  scikitlearn: ["scikit-learn"],
  // databases
  sql: ["SQL"],
  prisma: ["Prisma"],
  postgresql: ["PostgreSQL", "Postgres"],
  mysql: ["MySQL"],
  mongodb: ["MongoDB"],
  sqlite: ["SQLite"],
  redis: ["Redis"],
  firebase: ["Firebase"],
  supabase: ["Supabase"],
  oracle: ["Oracle"],
  // tools and platforms
  git: ["Git"],
  github: ["GitHub"],
  gitlab: ["GitLab"],
  githubactions: ["GitHub Actions"],
  docker: ["Docker"],
  kubernetes: ["Kubernetes", "K8s"],
  terraform: ["Terraform"],
  nginx: ["Nginx"],
  linux: ["Linux"],
  amazonwebservices: ["AWS", "Amazon Web Services"],
  googlecloud: ["Google Cloud", "GCP"],
  azure: ["Azure", "Microsoft Azure"],
  vercel: ["Vercel"],
  netlify: ["Netlify"],
  npm: ["npm"],
  vscode: ["VS Code", "Visual Studio Code"],
  androidstudio: ["Android Studio"],
  figma: ["Figma"],
  postman: ["Postman"],
  jest: ["Jest"],
  vitest: ["Vitest"],
  playwright: ["Playwright"],
  cypressio: ["Cypress"],
  wordpress: ["WordPress"],
  blender: ["Blender"],
  // websites, social profiles and certificate issuers
  email: ["Email"],
  linkedin: ["LinkedIn"],
  x: ["X", "Twitter"],
  medium: ["Medium"],
  devdotto: ["DEV", "dev.to"],
  stackoverflow: ["Stack Overflow"],
  instagram: ["Instagram"],
  youtube: ["YouTube"],
  facebook: ["Facebook"],
  google: ["Google"],
  meta: ["Meta"],
  cisco: ["Cisco"],
  coursera: ["Coursera"],
  udemy: ["Udemy"],
  hackerrank: ["HackerRank"],
  leetcode: ["LeetCode"],
  freecodecamp: ["freeCodeCamp"],
};

const DOMAINS: Record<string, string> = {
  "github.com": "github",
  "gitlab.com": "gitlab",
  "linkedin.com": "linkedin",
  "x.com": "x",
  "twitter.com": "x",
  "medium.com": "medium",
  "dev.to": "devdotto",
  "stackoverflow.com": "stackoverflow",
  "instagram.com": "instagram",
  "youtube.com": "youtube",
  "facebook.com": "facebook",
  "leetcode.com": "leetcode",
  "hackerrank.com": "hackerrank",
};

const byName = new Map(Object.entries(FILES).flatMap(([file, names]) => names.map((name) => [name.toLowerCase(), file])));

const path = (file: string | undefined) => (file ? `/images/logos/${file}.svg` : undefined);

export const logoFiles = Object.keys(FILES);

/**
 * The logo for a list item or tag. Only whole names match, so a sentence that mentions React gets
 * none, but any part of "Certificate · Coursera · 2025" can.
 */
export function logoFor(text: string): string | undefined {
  for (const part of text.split("·")) {
    const file = byName.get(part.trim().toLowerCase());
    if (file) return path(file);
  }
}

/** The logo of the website a link goes to. */
export function logoForLink(href: string): string | undefined {
  if (href.startsWith("mailto:")) return path("email");
  if (!URL.canParse(href)) return undefined;
  return path(DOMAINS[new URL(href).hostname.replace(/^www\./, "")]);
}
