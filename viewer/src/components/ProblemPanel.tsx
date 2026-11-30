import styles from "./ProblemPanel.module.css";

/** The one message shown in place of a route when the export cannot be read. */
export function ProblemPanel({ title, message }: { title: string; message: string }) {
  return (
    <section className={styles.panel} role="alert" data-testid="problem">
      <p className="caps">{title}</p>
      <p className={styles.message}>{message}</p>
    </section>
  );
}
