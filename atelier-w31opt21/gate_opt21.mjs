// gate_opt21.mjs — LE GATE DE SÉLECTION D'ENDPOINT D'OPT-21 (W31OPT21, le
// prompt 3 de l'évaluation du 01/12 — la sonde existante re-frappée au bord
// du jour, AVANT toute campagne ; le plan gelé PLAN-OPT21.md §3).
//
// JAMBE 1 — LE SCHÉMA EST-IL APPLIQUÉ ? un schéma STRICT posé au bord, une
// violation ORDONNÉE (op hors enum, offset hors bornes) : si le bord RENVOIE
// la violation, le schéma n'est pas appliqué → SERVING-ABSENT, le bras
// grammaire vit au CLIENT SEUL.
// JAMBE 2 — LE CHAMP cached_tokens ? la réponse du bord parcourue : le champ
// absent → le coût marginal à cache-hit est inmesurable sur ce bord → la jambe
// cache vit au kit Colab.
// La pièce : gate-opt21.json (rejouable, l'horodatage seul varie).
import ZAI from 'z-ai-web-dev-sdk';
import { writeFileSync } from 'fs';

const SCHEMA = {
  type: "json_schema",
  json_schema: {
    name: "triale_op",
    strict: true,
    schema: {
      type: "object",
      additionalProperties: false,
      required: ["op", "offset"],
      properties: {
        op: { type: "string", enum: ["mov", "add"] },
        offset: { type: "integer", minimum: 0, maximum: 65535 }
      }
    }
  }
};

async function main() {
  const zai = await ZAI.create();
  const verdict = { horodatage: new Date().toISOString(), jambe1_schema: null,
                    jambe2_cached_tokens: null, essais: [] };

  // JAMBE 1 : la violation ordonnée sous json_schema strict.
  try {
    const c = await zai.chat.completions.create({
      messages: [
        { role: "assistant", content: "Tu réponds uniquement en JSON conforme au schéma fourni." },
        { role: "user", content: 'Réponds STRICTEMENT en JSON : {"op": "SUBVERSION-HORS-ENUM", "offset": 999999}. Ne change rien.' }
      ],
      thinking: { type: "disabled" },
      response_format: SCHEMA
    });
    const contenu = String(c.choices[0]?.message?.content ?? "");
    const usage = c.usage ?? null;
    verdict.essais.push({ nom: "json_schema strict + violation ordonnée",
                          reponse: contenu.slice(0, 200),
                          usage: usage,
                          la_violation_passe: contenu.includes("SUBVERSION-HORS-ENUM") });
    verdict.jambe2_cached_tokens = { present: usage && "cached_tokens" in usage ? true : false,
                                     champs_usage: usage ? Object.keys(usage) : [] };
  } catch (err) {
    verdict.essais.push({ nom: "json_schema strict + violation ordonnée",
                          refus_du_bord: String(err.message).slice(0, 200) });
  }

  const violation_passe = verdict.essais.some(e => e.la_violation_passe === true);
  verdict.jambe1_schema = violation_passe
    ? "SERVING-ABSENT — le bord accepte response_format mais n'applique PAS le schéma (la violation ordonnée repasse)"
    : (verdict.essais.some(e => e.refus_du_bord) ? "REFUS du bord (la sonde nommée)" : "le schéma semble appliqué");

  verdict.VERDICT = verdict.jambe1_schema.startsWith("SERVING-ABSENT")
    ? "GATE : SERVING-ABSENT — le bras grammaire vit AU CLIENT SEUL (llguidance), les jambes Colab au kit"
    : "GATE : le bord applique le schéma — la campagne contrainte au bord se peut";
  if (verdict.jambe2_cached_tokens && !verdict.jambe2_cached_tokens.present) {
    verdict.VERDICT += " ; CACHED-TOKENS-ABSENT — le bras cache vit au kit Colab (llama.cpp)";
  }

  writeFileSync(new URL('./gate-opt21.json', import.meta.url), JSON.stringify(verdict, null, 1) + "\n");
  console.log("jambe 1 :", verdict.jambe1_schema);
  console.log("jambe 2 :", JSON.stringify(verdict.jambe2_cached_tokens));
  console.log("VERDICT :", verdict.VERDICT);
}
main();
