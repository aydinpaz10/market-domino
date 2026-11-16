// Safe cleanup: never deletes .next while a dev server for THIS project is running (its state lives in .next/dev; deleting it breaks the server with 500s).
// Detection uses both the dev lock file and a process scan, so a stale or missing lock cannot cause a destructive clean.
// Usage: npm run clean   (removes ./out and, only when no dev server is alive, ./.next)
import fs from "node:fs"; import path from "node:path"; import { execSync } from "node:child_process";
const root = process.cwd(); const next = path.join(root, ".next"); const lock = path.join(next, "dev", "lock");
const alive = (pid) => { try { process.kill(pid, 0); return true; } catch { return false; } };
const found = [];
try { const { pid, port } = JSON.parse(fs.readFileSync(lock, "utf8")); if (alive(pid)) found.push({ pid, port, via: "lock" }); } catch { /* no lock */ }
if (process.platform !== "win32") {
  try {
    const pids = execSync("pgrep -f 'next-server|next dev'", { encoding: "utf8" }).split("\n").map((x) => parseInt(x, 10)).filter(Boolean);
    for (const pid of pids) { try { const cwd = execSync(`lsof -a -d cwd -p ${pid} -Fn`, { encoding: "utf8" }).split("\n").find((l) => l.startsWith("n"))?.slice(1); if (cwd === root && !found.some((f) => f.pid === pid)) found.push({ pid, via: "process scan" }); } catch { /* process vanished */ } }
  } catch { /* pgrep found nothing */ }
}
fs.rmSync(path.join(root, "out"), { recursive: true, force: true }); console.log("removed ./out");
if (found.length) console.log(`kept ./.next: dev server running (pid ${found.map((f) => f.pid).join(", ")}). Stop it first to clean .next.`);
else { fs.rmSync(next, { recursive: true, force: true }); console.log("removed ./.next"); }
