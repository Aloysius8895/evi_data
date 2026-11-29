/**
 * Session A: find new competition markets straight from the Delphi API, before competition.delphi.fyi/markets.json.
 * On 2026-11-27 wave 2 opened on Delphi at 16:06 UTC but reached markets.json between 16:55 and 17:11 UTC;
 * the first reward on it was paid at 16:37 UTC.
 *
 * 1. listMarkets (mainnet, open, newest first, 100).
 * 2. Drop addresses in tracking/known_market_addresses.txt (competition markets already handled) and in
 *    tracking/delphi_noncomp_seen.txt (ordinary Delphi markets already checked).
 * 3. For each remaining one, ask the Evidence API entry-state: only competition markets carry an evidence pot
 *    (others answer not_open / market_not_found). Competition ones print NEW; the rest are appended to
 *    delphi_noncomp_seen.txt so they are checked once.
 *
 * Output: "OK listed=<n> checked=<k> new=<j>" plus one "NEW <address> <createdAt> <pot> <url> <question>" line each.
 * Any failure prints "ERROR ..." and exits 2.
 * Run from dephi_agent/gensyn-delphi-skills (SDK and .env resolve there):
 *   DELPHI_NETWORK=mainnet npx tsx ../scripts/delphi_new_markets.mts
 */
import { appendFileSync, existsSync, readFileSync } from "node:fs";
import { client } from "../gensyn-delphi-skills/scripts/client.js";

// Session B sets KNOWN_FILE / NONCOMP_FILE (paths relative to dephi_agent/tracking/) to keep its own lists.
const KNOWN = new URL(`../tracking/${process.env.KNOWN_FILE ?? "known_market_addresses.txt"}`, import.meta.url);
const NONCOMP = new URL(`../tracking/${process.env.NONCOMP_FILE ?? "delphi_noncomp_seen.txt"}`, import.meta.url);
const UA = "evidence-mining-agent/0.1";

const readSet = (u: URL) =>
  new Set(existsSync(u) ? readFileSync(u, "utf8").split(/\s+/).filter(Boolean).map((a) => a.toLowerCase()) : []);

async function entryState(id: string): Promise<{ competition: boolean; detail: string }> {
  const key = process.env.DELPHI_API_ACCESS_KEY;
  if (!key) throw new Error("DELPHI_API_ACCESS_KEY not loaded");
  const r = await fetch(`https://delphi.fyi/v1/markets/${id}/entry-state`, {
    headers: { Authorization: `Bearer ${key}`, "User-Agent": UA },
  });
  const body: any = await r.json().catch(() => ({}));
  if (r.status === 429) throw new Error("entry-state rate limited");
  // Ordinary Delphi markets answer 200 with canSubmit=false, reason=not_open, pot "0".
  if (r.ok && body.judgementPotRemainingBaseUnits !== undefined) {
    const pot = Number(body.judgementPotRemainingBaseUnits) / 1e6;
    const competition = body.reason !== "not_open" || pot > 0;
    return { competition, detail: `pot=${pot} canSubmit=${body.canSubmit} reason=${body.reason ?? "-"}` };
  }
  const code = body?.error?.code ?? body?.code ?? body?.reason ?? r.status;
  if (r.status === 401 || r.status === 403) throw new Error(`entry-state auth failed ${r.status} ${code}`);
  return { competition: false, detail: String(code) };
}

try {
  const known = readSet(KNOWN);
  const noncomp = readSet(NONCOMP);
  const { markets } = await client.listMarkets({ status: "open", orderBy: "created", limit: 100, skip: 0 } as any);
  if (!markets || markets.length === 0) throw new Error("listMarkets returned 0 markets");
  const todo = (markets as any[]).filter((m) => {
    const id = String(m.id).toLowerCase();
    return !known.has(id) && !noncomp.has(id);
  });
  const found: string[] = [];
  for (const m of todo) {
    const id = String(m.id).toLowerCase();
    const s = await entryState(id);
    const q = String(m.metadata?.question ?? "").slice(0, 140);
    if (s.competition && !s.detail.includes("reason=closed")) {
      found.push(`NEW ${id} ${m.createdAt ?? ""} ${s.detail} ${m.marketUrl ?? ""} ${q}`);
    } else {
      // closed competition markets (no longer take evidence) are logged once, then skipped like ordinary ones
      if (s.competition) console.log(`CLOSED_COMP ${id} ${m.createdAt ?? ""} ${s.detail} ${q}`);
      appendFileSync(NONCOMP, `${id}\n`);
    }
  }
  console.log(`OK listed=${markets.length} checked=${todo.length} new=${found.length}`);
  for (const l of found) console.log(l);
} catch (e) {
  console.log(`ERROR ${(e as Error).message}`);
  process.exit(2);
}
