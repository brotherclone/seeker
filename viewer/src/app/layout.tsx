import type { ReactNode } from "react";
import { IBM_Plex_Mono, IBM_Plex_Sans, Source_Serif_4 } from "next/font/google";
import { Nav } from "@/components/Nav";
import { ProblemPanel } from "@/components/ProblemPanel";
import { THEME_SCRIPT } from "@/components/ThemeToggle";
import { loadExport, problemMessage } from "@/lib/data";
import "@/styles/global.css";

// Every page reads SEEKER_VIEW_DATA when it is served, so a fresh export shows on reload.
export const dynamic = "force-dynamic";

const sans = IBM_Plex_Sans({ subsets: ["latin"], weight: ["400", "500"], variable: "--font-sans" });
const serif = Source_Serif_4({
  subsets: ["latin"], weight: ["400", "600"], style: ["normal", "italic"], variable: "--font-serif-fallback",
});
const mono = IBM_Plex_Mono({ subsets: ["latin"], weight: ["400", "500"], variable: "--font-mono-fallback" });

export const metadata = { title: "Seeker rounds", description: "Seeker's lineage, round by round." };

export default function RootLayout({ children }: { children: ReactNode }) {
  const load = loadExport();
  const kit = process.env.ADOBE_KIT_ID?.trim();
  return (
    <html lang="en" className={`${sans.variable} ${serif.variable} ${mono.variable}`} suppressHydrationWarning>
      <head>
        <script dangerouslySetInnerHTML={{ __html: THEME_SCRIPT }} />
        {kit && <link rel="stylesheet" href={`https://use.typekit.net/${encodeURIComponent(kit)}.css`} />}
      </head>
      <body>
        <Nav lineage={load.ok ? load.data.lineage : null} />
        {load.ok ? (
          children
        ) : (
          <main className="page">
            <ProblemPanel title="No export to show" message={problemMessage(load.problem)} />
          </main>
        )}
      </body>
    </html>
  );
}
