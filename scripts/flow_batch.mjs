// Run one Flow image batch on the CURRENT flow-mcp build, even when the app's own Flow connector is older.
//
//   node <skill>/scripts/flow_batch.mjs batch.json
//
// batch.json = the flow_agent_images arguments: {"project", "aspect_ratio", "scenes", "references",
// "scene_references"}. Prints flow_status, the job, its progress, and the finished files.
//
// Why: Claude Desktop keeps its flow-mcp process for days, so a fix built since (collections = one ZIP per batch,
// 20-scene chunks, matching by distinct words) is missing there until the app restarts. Tell-tale sign: the
// flow_download tool has no `collection` option. This starts the built dist/index.js on its own port and home, so
// it owns its queue and never touches the app's process or its token. It attaches to the Flow Chrome that is
// already running (CDP 9333). Only run it while no other Flow job is running.
import { readFileSync } from "node:fs";
import { homedir } from "node:os";
import { join } from "node:path";

const FLOW = process.env.FLOW_MCP_DIR ?? join(homedir(), "flow-mcp");
const sdk = (p) => import(join(FLOW, "node_modules/@modelcontextprotocol/sdk/dist/esm", p));
const { Client } = await sdk("client/index.js");
const { StdioClientTransport } = await sdk("client/stdio.js");

const file = process.argv[2];
if (!file) { console.error("usage: node flow_batch.mjs batch.json"); process.exit(1); }
const args = JSON.parse(readFileSync(file, "utf8"));

const client = new Client({ name: "viral-short-batch", version: "1" });
await client.connect(new StdioClientTransport({
  command: "node", args: [join(FLOW, "dist/index.js")], cwd: FLOW,
  env: { ...process.env, FLOW_MCP_PORT: process.env.FLOW_MCP_PORT ?? "8799",
         FLOW_MCP_HOME: process.env.FLOW_MCP_HOME ?? join(homedir(), ".flow-mcp-batch") },
}));
const call = async (name, a = {}) => {
  const r = await client.callTool({ name, arguments: a }, undefined, { timeout: 960_000 });
  const t = r.content?.[0]?.text ?? "{}";
  try { return JSON.parse(t); } catch { return { text: t, isError: r.isError }; }
};

const st = await call("flow_status", { detailed: false });
console.log("STATUS", JSON.stringify(st.flow ?? st));
if (!st.flow?.signedIn || !st.flow?.inProject) { console.log("Flow is not ready:", st.hint ?? ""); process.exit(2); }
const job = await call("flow_agent_images", args);
console.log("JOB", JSON.stringify(job));
let w;
do {
  w = await call("flow_wait", { timeout_seconds: 40 });
  const j = (w.jobs ?? []).at(-1);
  console.log(new Date().toISOString().slice(11, 19), j ? `${j.id}:${j.status} ${j.progress ?? ""}` : JSON.stringify(w).slice(0, 200));
} while (!w.finished);
console.log("RESULT", JSON.stringify(w.jobs, null, 1));
await client.close();
process.exit(0);
