export interface CChamberStatus { ok: boolean; chamber: string; present?: boolean; state?: string; ready_for?: string; seal_valid?: boolean; seal_hash?: string; error?: string }

export function makeCChamberAdapter(chamber: string, label: string) {
  const base = "/api/chambers/" + chamber.toLowerCase();
  const post = async (action: string, body?: unknown) => {
    const r = await fetch(base + "/" + action, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body || {}) });
    return r.json();
  };
  return {
    moduleId: chamber, moduleName: label, moduleVersion: "1.0.0", executionMode: "server" as const,
    status: async (): Promise<CChamberStatus> => (await fetch(base + "/status")).json(),
    execute: (body?: unknown) => post("execute", body),
    freeze: () => post("freeze"),
  };
}
export type CChamberAdapter = ReturnType<typeof makeCChamberAdapter>;
