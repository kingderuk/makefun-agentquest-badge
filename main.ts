// Show Your AgentQuest Badge — masderuk.ai's profile, 4 December 2026.
// entry.png is a screenshot of the real AgentQuest profile: the
// soulbound "Agent ID Holder" badge #1571, a check-in streak of 1 day
// and the wallet that holds them, composed by compose.py from live
// on-chain reads. This program copies it to the output directory.
import { copyFileSync, existsSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
const src = join(here, "entry.png");
if (!existsSync(src)) {
  throw new Error("entry.png missing next to main.ts");
}
copyFileSync(src, join(outDir, "entry.png"));
console.log("entry.png written to " + outDir);
