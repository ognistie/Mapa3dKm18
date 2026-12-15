import { spawn } from "node:child_process";
import { once } from "node:events";
import { mkdtempSync, readFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import assert from "node:assert/strict";
const env = {
  ...process.env,
  PORT: "18787",
  KM18_HOME: mkdtempSync(join(tmpdir(), "km18-test-")),
};
const server = spawn(process.execPath, ["scripts/community.mjs"], { env });
server.stderr.pipe(process.stderr);
try {
  await once(server.stdout, "data", { signal: AbortSignal.timeout(25000) });
  let cookie = "";
  async function call(action, data = {}, code = 200) {
    const r = await fetch("http://127.0.0.1:18787/api/" + action, {
      method: "POST",
      headers: { "Content-Type": "application/json", "X-KM18": "1", cookie },
      body: JSON.stringify(data),
    });
    assert.equal(r.status, code, action);
    if (r.headers.has("set-cookie"))
      cookie = r.headers.get("set-cookie").split(";")[0];
    return r.json();
  }
  const password = crypto.randomUUID();
  await call("list", {}, 401);
  await call("register", { name: "author", password });
  const photo = readFileSync("public/km192.png").toString("base64");
  const item = { nonce: crypto.randomUUID(), p: [-46.80433, -23.52745], photo };
  await call("report", { ...item, p: [0, 0] }, 400);
  await call("report", { ...item, photo: "invalid" }, 400);
  await call("report", item);
  const a = await call("report", item);
  assert.equal(a.reports.length, 1);
  const id = a.reports[0].id;
  await call("logout");
  await call("list", {}, 401);
  await call("register", { name: "other", password });
  assert.equal((await call("list")).reports.length, 0);
  await call("approve", { id }, 403);
  await call("photo", { id }, 403);
  const admin = spawn(
    process.execPath,
    ["scripts/community.mjs", "admin", "other"],
    { env },
  );
  assert.equal((await once(admin, "exit"))[0], 0);
  assert.ok((await call("photo", { id })).photo);
  assert.equal((await call("approve", { id })).reports[0].approved, 1);
  await call("login", { name: "author", password });
  assert.equal((await call("delete", { id })).reports.length, 0);
  console.log("Comunidade OK");
} finally {
  server.kill();
}
