import Link from "next/link";
import type { LineageExport } from "@/types/export";
import { dayTime, roman } from "@/lib/format";
import { ThemeToggle } from "./ThemeToggle";
import styles from "./Nav.module.css";

export function Nav({ lineage }: { lineage: LineageExport | null }) {
  const numbers = lineage?.round_numbers ?? [];
  const latest = numbers.length ? numbers[numbers.length - 1] : null;
  const pending = lineage?.schedule_snapshot.review_pending ?? false;
  return (
    <header className={styles.bar}>
      <nav className={styles.nav} aria-label="Main">
        <Link href="/" className={styles.brand}>Seeker</Link>
        <Link href="/">Lineage</Link>
        {latest !== null && <Link href={`/round/${latest}`}>Round {roman(latest)}</Link>}
        <Link href="/review" className={styles.review}>
          Review
          {pending && <span className={styles.pending} data-testid="pending-tag">PENDING</span>}
        </Link>
      </nav>
      <div className={styles.meta}>
        {lineage && (
          <span className="caps" data-testid="exported-at">exported {dayTime(lineage.exported_at)}</span>
        )}
        <ThemeToggle />
      </div>
    </header>
  );
}
