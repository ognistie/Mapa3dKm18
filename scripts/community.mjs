import { createServer } from "node:http";
import { DatabaseSync } from "node:sqlite";
import { scrypt, randomBytes, timingSafeEqual } from "node:crypto";
import { promisify } from "node:util";
import { mkdirSync, readFileSync } from "node:fs";
import { homedir } from "node:os";
import { join } from "node:path";
import sharp from "sharp";
import { booleanPointInPolygon } from "@turf/turf";
const area = JSON.parse(
  readFileSync(new URL("../src/region.json", import.meta.url)),
);
const dir = process.env.KM18_HOME || join(homedir(), ".km18");
mkdirSync(dir, { recursive: true, mode: 0o700 });
const db = new DatabaseSync(join(dir, "community.sqlite"));
db.exec(`CREATE TABLE IF NOT EXISTS users(name TEXT PRIMARY KEY,salt TEXT,key BLOB,admin INTEGER DEFAULT 0);
CREATE TABLE IF NOT EXISTS reports(id INTEGER PRIMARY KEY,owner TEXT,x REAL,y REAL,date TEXT,photo BLOB,approved INTEGER DEFAULT 0,nonce TEXT,UNIQUE(owner,nonce));`);
if (process.argv[2] === "admin") {
  if (
    !db.prepare("UPDATE users SET admin=1 WHERE name=?").run(process.argv[3])
      .changes
  )
    throw Error("Conta inexistente");
  process.exit();
}
const sessions = new Map(),
  limits = new Map();
const rand = () => randomBytes(32).toString("hex");
const key = promisify(scrypt);
createServer(async (req, res) => {
  res.setHeader("Cache-Control", "no-store");
  res.setHeader("Content-Type", "application/json");
  const send = (data, status = 200) => {
    res.statusCode = status;
    res.end(JSON.stringify(data));
  };
  const fail = (code = 400) =>
    send({ error: "Operação não autorizada ou inválida" }, code);
  try {
    if (
      req.method !== "POST" ||
      req.headers["content-type"] !== "application/json" ||
      req.headers["x-km18"] !== "1"
    )
      return fail(403);
    const ip = req.socket.remoteAddress,
      now = Date.now();
    for (const [id, s] of sessions) if (s.end < now) sessions.delete(id);
    const token = req.headers.cookie?.match(/(?:^|; )km18=([a-f0-9]{64})/)?.[1];
    const user = sessions.get(token)?.name;
    const admin =
      user &&
      db.prepare("SELECT admin FROM users WHERE name=?").get(user)?.admin === 1;
    const chunks = [];
    let size = 0;
    for await (const c of req) {
      size += c.length;
      if (size > 3000000) return fail(413);
      chunks.push(c);
    }
    const { name, password, p, photo, id, nonce } = JSON.parse(
      Buffer.concat(chunks).toString(),
    );
    const action = req.url;
    if (action === "/api/login" || action === "/api/register") {
      const attempts = (limits.get(ip) || []).filter((t) => now - t < 60000);
      limits.set(ip, [...attempts, now]);
      if (attempts.length >= 8) return fail(429);
      if (
        typeof name !== "string" ||
        !/^\w{3,32}$/.test(name) ||
        typeof password !== "string" ||
        password.length < 12 ||
        password.length > 128
      )
        return fail();
      const row = db.prepare("SELECT * FROM users WHERE name=?").get(name);
      const salt = row?.salt || rand(),
        hash = await key(password, salt, 64);
      if (action === "/api/register") {
        if (row) return fail(409);
        db.prepare("INSERT INTO users(name,salt,key) VALUES (?,?,?)").run(
          name,
          salt,
          hash,
        );
      } else if (!row || !timingSafeEqual(hash, row.key)) return fail(401);
      const sid = rand();
      sessions.set(sid, { name, end: now + 3600000 });
      res.setHeader(
        "Set-Cookie",
        "km18=" +
          sid +
          "; HttpOnly; SameSite=Strict; Path=/api; Max-Age=3600" +
          (process.env.NODE_ENV === "production" ? "; Secure" : ""),
      );
      return send({ name });
    }
    if (!user) return fail(401);
    if (action === "/api/logout") {
      sessions.delete(token);
      return send({});
    }
    if (action === "/api/report") {
      if (
        !Array.isArray(p) ||
        p.length !== 2 ||
        !p.every(Number.isFinite) ||
        !booleanPointInPolygon(p, area) ||
        typeof nonce !== "string" ||
        !/^[\da-f-]{36}$/.test(nonce)
      )
        return fail();
      if (
        db.prepare("SELECT count(*) n FROM reports WHERE owner=?").get(user)
          .n >= 50
      )
        return fail(429);
      let bytes = null;
      if (photo) {
        const img = sharp(Buffer.from(photo, "base64"), {
          limitInputPixels: 16000000,
        });
        if (!["jpeg", "png", "webp"].includes((await img.metadata()).format))
          return fail();
        bytes = await img
          .rotate()
          .resize({
            width: 900,
            height: 900,
            fit: "inside",
            withoutEnlargement: true,
          })
          .jpeg()
          .toBuffer();
      }
      db.prepare(
        "INSERT OR IGNORE INTO reports(owner,x,y,date,photo,nonce) VALUES(?,?,?,?,?,?)",
      ).run(user, ...p, new Date().toISOString(), bytes, nonce);
    } else if (action === "/api/approve" && admin)
      db.prepare("UPDATE reports SET approved=1 WHERE id=?").run(id);
    else if (action === "/api/delete")
      db.prepare("DELETE FROM reports WHERE id=? AND (owner=? OR ?=1)").run(
        id,
        user,
        +admin,
      );
    else if (action === "/api/photo") {
      const r = db
        .prepare("SELECT photo FROM reports WHERE id=? AND (owner=? OR ?=1)")
        .get(id, user, +admin);
      if (!r?.photo) return fail(403);
      return send({ photo: Buffer.from(r.photo).toString("base64") });
    } else if (action !== "/api/list") return fail(403);
    const reports = db
      .prepare(
        "SELECT id,owner=? mine,round(x,4) x,round(y,4) y,date,approved,photo IS NOT NULL photo FROM reports WHERE approved=1 OR owner=? OR ?=1 ORDER BY id DESC LIMIT 100",
      )
      .all(user, user, +admin);
    send({ name: user, admin, reports });
  } catch {
    fail();
  }
}).listen(Number(process.env.PORT || 8787), "127.0.0.1", () =>
  console.log("KM18 API local pronta"),
);
