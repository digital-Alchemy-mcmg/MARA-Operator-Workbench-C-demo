import fs from "fs";
import path from "path";
import { execFile } from "child_process";

const STORE = process.env.MARA_C_STORE || path.join(process.cwd(), ".mara-c-store");

function runChamber(chamber: string, action: string): Promise<any> {
  return new Promise((resolve) => {
    execFile("python3", ["-m", "Mara.C." + chamber + ".runner", action, "--store", STORE], { cwd: process.cwd(), timeout: 60000 }, (_err, stdout, stderr) => {
      try { resolve(JSON.parse(String(stdout).trim().split("\n").pop() || "{}")); }
      catch { resolve({ ok: false, chamber: chamber.toUpperCase(), error: String(stderr || stdout || "runner failed") }); }
    });
  });
}

export function registerCChamber(app: any, chamber: string, inputFile?: string) {
  const base = "/api/chambers/" + chamber;
  app.get(base + "/status", async (_req: any, res: any) => { res.json(await runChamber(chamber, "status")); });
  app.post(base + "/execute", async (req: any, res: any) => {
    if (inputFile && req.body && req.body.dossier) {
      fs.mkdirSync(STORE, { recursive: true });
      fs.writeFileSync(path.join(STORE, inputFile), JSON.stringify(req.body.dossier, null, 2));
    }
    const out = await runChamber(chamber, "execute");
    res.status(out.ok ? 200 : 422).json(out);
  });
  app.post(base + "/freeze", async (_req: any, res: any) => {
    const out = await runChamber(chamber, "freeze");
    res.status(out.ok ? 200 : 422).json(out);
  });
}
