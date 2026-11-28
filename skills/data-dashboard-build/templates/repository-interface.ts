/**
 * templates/repository-interface.ts
 *
 * Copy into `src/lib/repo/` and retype for your own tables. The pattern that
 * matters: ONE interface, two adapters (seeded snapshot vs SQL), and all maths
 * living outside the adapters so `DATA_SOURCE=json|timescale` cannot change a
 * single number. Filters are the same query contract on every endpoint.
 */

import type { ReportFilters } from "@/lib/types";

export interface ReportSource {
  kind: "json" | "timescale";
  /** one method per table; the optional filter is the shared query contract */
  selGroup(): Promise<SelGroup[]>;
  sesi(f?: ReportFilters): Promise<SesiSel[]>;
  jurnal(f?: ReportFilters): Promise<JurnalBulanan[]>;
  /* …one method per table… */
}

/* ------------------------------- filters --------------------------------- */

/** The dimension filters join through sel_group — alias it `g` in every query. */
const clausesFor = (f: ReportFilters, alias = "t") => {
  const clauses: string[] = [];
  const params: unknown[] = [];
  const push = (sql: string, v: string) => {
    params.push(v);
    clauses.push(sql.replace("?", `$${params.length}`));
  };
  if (f.sel) push(`${alias}.sel = ?`, f.sel);
  if (f.covenant) push(`g.covenant = ?`, f.covenant); // needs the join below
  if (f.angkatan) push(`g.angkatan = ?`, f.angkatan); // needs the join below
  if (f.bulanFrom) push(`${alias}.bulan >= ?`, f.bulanFrom);
  if (f.bulanTo) push(`${alias}.bulan <= ?`, f.bulanTo);
  return { sql: clauses.length ? `WHERE ${clauses.join(" AND ")}` : "", params };
};

/** Covenant/angkatan filters only work with this join — always use it. */
const withGroup = (table: string) =>
  `SELECT t.* FROM ${table} t LEFT JOIN sel_group g ON g.sel = t.sel`;

/* ---------------------------- default adapter ---------------------------- */

/** Snapshot that ships with the repo. Zero dependencies. */
export function createJsonSource(): ReportSource {
  const data = loadReport(); // static import of src/lib/data/report.json (server-only!)
  const info = Object.fromEntries(data.sel_group.map((g) => [g.sel, g]));
  const bySel = <T extends { sel: string }>(rows: T[], f: ReportFilters) =>
    rows.filter((r) => matchSel(r, f, info));
  const bySelBulan = <T extends { sel: string; bulan: string }>(rows: T[], f: ReportFilters) =>
    rows.filter((r) => matchSel(r, f, info) && matchBulan(r, f));

  return {
    kind: "json",
    selGroup: async () => data.sel_group,
    sesi: async (f = {}) => bySelBulan(data.sesi_sel, f),
    jurnal: async (f = {}) => bySelBulan(data.jurnal_bulanan, f),
  };
}

/**
 * SQL adapter: same contract, filters become WHERE clauses.
 * Keep heavy Node drivers (pg, mysql2…) behind a NON-LITERAL dynamic import so
 * bundlers for edge runtimes leave them out — see
 * nextjs-workers-deployment → "Node drivers must not be statically bundled".
 */
export function createSqlSource(): ReportSource {
  return {
    kind: "timescale",
    selGroup: async () => (await pool()).query<SelGroup>("SELECT * FROM sel_group").rows,
    sesi: async (f = {}) => {
      const w = clausesFor(f);
      return (await pool()).query<SesiSel>(`${withGroup("sesi_sel")} ${w.sql}`, w.params).rows;
    },
    jurnal: async (f = {}) => {
      const w = clausesFor(f);
      return (await pool()).query<JurnalBulanan>(`${withGroup("jurnal_bulanan")} ${w.sql}`, w.params).rows;
    },
  } as ReportSource;
}

/** Factory picked by env — nothing above this line knows which one is live. */
export function getSource(): ReportSource {
  return process.env.DATA_SOURCE === "timescale" ? createSqlSource() : createJsonSource();
}

/* helpers you already own: loadReport(), matchSel(), matchBulan(), pool() */
