import { makeCChamberAdapter } from "./cChamberAdapter";
export const c1Adapter = makeCChamberAdapter("C1", "C1 Claim entitlement");
export const cRegistry: Record<string, ReturnType<typeof makeCChamberAdapter>> = { C1: c1Adapter, C2: makeCChamberAdapter("C2", "C2 Compose"), C3: makeCChamberAdapter("C3", "C3 Review"), C4: makeCChamberAdapter("C4", "C4 Validate"), C5: makeCChamberAdapter("C5", "C5 Present and release") };
