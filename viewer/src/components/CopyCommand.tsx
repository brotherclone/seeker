"use client";

import { useState } from "react";
import styles from "./CopyCommand.module.css";

/** The sign-off command with a copy button. The viewer only shows it; Gabe runs it. */
export function CopyCommand({ command }: { command: string }) {
  const [state, setState] = useState<"idle" | "copied" | "failed">("idle");
  return (
    <div className={styles.box}>
      <code className={styles.command} data-testid="approve-command">{command}</code>
      <button
        type="button"
        className={styles.button}
        data-testid="copy"
        onClick={async () => {
          try {
            await navigator.clipboard.writeText(command);
            setState("copied");
          } catch {
            setState("failed");
          }
        }}
      >
        {state === "copied" ? "copied" : state === "failed" ? "copy failed: select the text" : "copy"}
      </button>
    </div>
  );
}
