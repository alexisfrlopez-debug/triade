// bridge.mjs — LE CONVOI NODE DE LA CAMPAGNE W35P3ADD (le prompt 3, vague 35).
// Un processus persistant : lit des lignes JSON sur stdin, appelle le bord
// principal (z-ai SDK) AVEC le schéma fermé posé au champ response_format,
// écrit une ligne JSON sur stdout. Le compte (usage) vient du LOG de l'API.
//
// Ligne entrante : {"id": N, "system": "...", "prompt": "..."}
// Ligne sortante : {"id": N, "ok": true, "content": "...", "usage": {...},
//                   "model": "...", "resp_id": "...", "created": ...}
//                  | {"id": N, "ok": false, "error": "..."}
import ZAI from 'z-ai-web-dev-sdk';
import * as readline from 'node:readline';

const SCHEMA_BORD = {
  type: "json_schema",
  json_schema: {
    name: "triale_pointeur_add",
    strict: true,
    schema: {
      type: "object",
      additionalProperties: false,
      required: ["op", "offset"],
      properties: {
        op: { enum: ["mov", "add", "sub", "xor", "and", "or", "cmp", "test", "jcc", "call", "ret"] },
        dst: {
          type: "object", additionalProperties: false, required: ["type", "valeur"],
          properties: { type: { enum: ["reg", "imm", "mem", "cst", "lbl"] }, valeur: { type: ["string", "integer"] } }
        },
        src: {
          type: "object", additionalProperties: false, required: ["type", "valeur"],
          properties: { type: { enum: ["reg", "imm", "mem", "cst", "lbl"] }, valeur: { type: ["string", "integer"] } }
        },
        offset: { type: "integer", minimum: 0, maximum: 65535 }
      }
    }
  }
};

async function main() {
  const zai = await ZAI.create();
  const rl = readline.createInterface({ input: process.stdin, terminal: false });
  for await (const ligne of rl) {
    const s = ligne.trim();
    if (!s) continue;
    let req;
    try { req = JSON.parse(s); } catch (e) {
      process.stdout.write(JSON.stringify({ id: null, ok: false, error: "ligne non JSON: " + e.message }) + "\n");
      continue;
    }
    const messages = [];
    if (req.system) messages.push({ role: "system", content: req.system });
    messages.push({ role: "user", content: req.prompt });
    try {
      const completion = await zai.chat.completions.create({
        messages,
        thinking: { type: "disabled" },
        response_format: SCHEMA_BORD,
      });
      const c = completion.choices?.[0]?.message?.content ?? "";
      process.stdout.write(JSON.stringify({
        id: req.id, ok: true, content: c,
        usage: completion.usage ?? null,
        model: completion.model ?? "",
        resp_id: completion.id ?? "",
        created: completion.created ?? null,
        response_format_pose: true,
      }) + "\n");
    } catch (err) {
      process.stdout.write(JSON.stringify({
        id: req.id, ok: false, error: String(err?.message ?? err).slice(0, 500),
      }) + "\n");
    }
  }
}
main().catch((e) => { process.stderr.write("bridge fatal: " + e.message + "\n"); process.exit(1); });
