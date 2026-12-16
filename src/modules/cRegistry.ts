import { makeCChamberAdapter } from "./cChamberAdapter";
export const c1Adapter = makeCChamberAdapter("C1", "C1 Claim entitlement");
export const cRegistry: Record<string, ReturnType<typeof makeCChamberAdapter>> = { C1: c1Adapter };
