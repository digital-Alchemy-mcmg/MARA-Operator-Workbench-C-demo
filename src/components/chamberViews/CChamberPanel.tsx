import React, { useEffect, useState } from "react";
import { cRegistry } from "../../modules/cRegistry";
import type { CChamberStatus } from "../../modules/cChamberAdapter";

export function CChamberPanel({ chamber }: { chamber: string }) {
  const adapter = cRegistry[chamber];
  const [status, setStatus] = useState<CChamberStatus | null>(null);
  const [msg, setMsg] = useState("");
  const refresh = () => { if (adapter) adapter.status().then(setStatus).catch((e) => setMsg(String(e))); };
  useEffect(refresh, [chamber]);
  if (!adapter) return null;
  const act = async (fn: () => Promise<any>) => { const out = await fn(); setMsg(JSON.stringify(out)); refresh(); };
  return (
    <section aria-label={adapter.moduleName}>
      <h3>{adapter.moduleName}</h3>
      <p>State: {status ? String(status.state || "unknown") : "loading"}{status && status.ready_for ? " - ready for " + status.ready_for : ""}</p>
      {status && status.seal_hash ? <p>Seal: {status.seal_hash.slice(0, 16)}...</p> : null}
      <button onClick={() => act(() => adapter.execute())}>Execute</button>
      <button onClick={() => act(() => adapter.freeze())}>Freeze (seal)</button>
      {msg ? <pre>{msg}</pre> : null}
    </section>
  );
}
