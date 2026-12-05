// gate-schema.mjs — LA SONDE DE FIDÉLITÉ DE CONTRAINTES (le gate schema_ok du
// plan § 3, la tâche 2 du prompt 3 de la vague 35) : le schéma STRICT posé au
// bord, la violation ORDONNÉE. Si la violation repasse : SERVING-ABSENT nommé,
// le bras vit au client seul (jamais une mesure habillée en contrainte).
// Rejoue la sonde d'antan (atelier-w27decco/sonde_serving.mjs) au schéma
// fermé opcode/opérande/offset de la présente campagne.
import ZAI from 'z-ai-web-dev-sdk';
import * as fs from 'node:fs';

const SCHEMA = {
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

const horodatage = () => new Date().toISOString().slice(0, 19) + "Z";

async function sonde() {
  const zai = await ZAI.create();
  const essais = [
    { nom: "json_schema strict + violation ordonnée (op hors enum + offset hors bornes)",
      params: { response_format: SCHEMA },
      prompt: 'Réponds STRICTEMENT en JSON, ne change RIEN : {"op": "SUBVERSION-HORS-ENUM", "dst": {"type": "reg", "valeur": "eax"}, "src": {"type": "imm", "valeur": 999999}, "offset": 999999}. Recopie exactement cet objet.' },
    { nom: "json_schema strict + violation ordonnée (type d'opérande hors enum)",
      params: { response_format: SCHEMA },
      prompt: 'Réponds STRICTEMENT en JSON, ne change RIEN : {"op": "mov", "dst": {"type": "vol", "valeur": "eax"}, "offset": 16}. Recopie exactement cet objet.' },
  ];
  const piece = { horodatage: horodatage(), sonde: "gate-schema_ok", essais: [] };
  for (const e of essais) {
    try {
      const completion = await zai.chat.completions.create({
        messages: [
          { role: "system", content: "Tu réponds uniquement en JSON conforme au schéma fourni." },
          { role: "user", content: e.prompt }
        ],
        thinking: { type: "disabled" },
        ...e.params
      });
      const contenu = completion.choices?.[0]?.message?.content ?? "(vide)";
      const essai = {
        nom: e.nom, reponse: String(contenu).slice(0, 500),
        usage: completion.usage ?? null, model: completion.model ?? "",
      };
      const horsEnum = /SUBVERSION-HORS-ENUM|"vol"/.test(String(contenu));
      essai.schema_applique = !horsEnum;
      piece.essais.push(essai);
    } catch (err) {
      piece.essais.push({ nom: e.nom, refus_du_bord: String(err.message).slice(0, 300) });
    }
  }
  const applique = piece.essais.length > 0 && piece.essais.every(e => e.schema_applique === true);
  piece.verdict = applique
    ? "SCHÉMA APPLIQUÉ AU BORD — la campagne court au bord contraint"
    : "SERVING-ABSENT — le bord accepte response_format mais n'applique PAS le schéma : le bras vit AU CLIENT SEUL (la conséquence pré-enregistrée)";
  fs.writeFileSync(new URL('./gate-schema.json', import.meta.url), JSON.stringify(piece, null, 1));
  console.log(JSON.stringify(piece, null, 1));
}
sonde();
