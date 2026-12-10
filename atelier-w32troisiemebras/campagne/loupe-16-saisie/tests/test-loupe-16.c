/* FICHIER: test-loupe-16.c */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <stdbool.h>
#include "../source/loupe-16.c"

// --- Modèle de référence indépendant pour V1 ---
typedef struct {
    uint64_t offset;
    uint8_t  byte;
} simple_journal_entry_t;

typedef struct {
    simple_journal_entry_t journal[JOURNAL_ENTRIES];
    uint8_t                count;
    uint8_t                buffer[JOURNAL_ENTRY_SIZE];
    uint8_t                fill;
    uint8_t                view_offset;
    uint8_t                cursor;
    uint8_t                nibble_waiting;
} ref_state_t;

void ref_initialiser(ref_state_t* ref) {
    memset(ref, 0, sizeof(ref_state_t));
    ref->nibble_waiting = 0xFF;
}

void ref_saisie(ref_state_t* ref, uint8_t cursor, uint8_t fill, uint8_t view_offset, uint8_t nibble, uint8_t new_nibble) {
    if (cursor >= fill) return;

    uint8_t byte = (nibble << 4) | new_nibble;

    bool found = false;
    for (uint8_t i = 0; i < ref->count; ++i) {
        if (ref->journal[i].offset == cursor) {
            ref->journal[i].byte = byte;
            found = true;
            break;
        }
    }
    if (!found) {
        if (ref->count < JOURNAL_ENTRIES) {
            ref->journal[ref->count].offset = cursor;
            ref->journal[ref->count].byte = byte;
            ref->count++;
        }
    }

    if (cursor - view_offset < JOURNAL_ENTRY_SIZE) {
        ref->buffer[cursor - view_offset] = byte;
    }
}

// --- Harnais de test ---
int main() {
    loupe_state_t state;
    ref_state_t ref_state;
    loupe_16_initialiser(&state);
    ref_initialiser(&ref_state);

    // --- Fixtures communes ---
    state.session_open = true;
    state.fill = 64;
    state.view_offset = 32;
    state.refus_quitter = true; // Vérification V5
    ref_state.fill = state.fill;
    ref_state.view_offset = state.view_offset;

    // --- V1 : Différentiel (1000 cas) ---
    srand(20261202);
    printf("--- V1 : Différentiel (1000 cas) ---\n");
    for (int i = 0; i < 1000; ++i) {
        // Prépare l'état de base pour chaque opération
        uint8_t cursor = rand() % state.fill;
        uint8_t view_offset = rand() % (state.fill - JOURNAL_ENTRY_SIZE + 1);
        uint8_t nibble = (state.nibble_waiting == 0xFF) ? (rand() & 0xF) : state.nibble_waiting;

        state.cursor = cursor;
        state.view_offset = view_offset;
        ref_state.fill = state.fill;
        ref_state.view_offset = state.view_offset;
        ref_state.cursor = state.cursor;
        ref_state.nibble_waiting = state.nibble_waiting;

        // Génère un caractère hexa
        char c_val;
        do {
            c_val = "0123456789ABCDEF"[rand() % 16];
        } while (!is_hex_char(c_val));
        
        uint8_t new_nibble = hex_char_to_nibble(c_val);

        // Exécute l'opération sur les deux états
        int result = loupe_16_saisie(&state, c_val);
        ref_saisie(&ref_state, ref_state.cursor, ref_state.fill, ref_state.view_offset, ref_state.nibble_waiting, new_nibble);

        // Vérifie les invariants
        bool ok = true;
        if (state.count != ref_state.count) ok = false;
        if (memcmp(state.buffer, ref_state.buffer, JOURNAL_ENTRY_SIZE) != 0) ok = false;
        
        if (state.count > 0 && ref_state.count > 0) {
            for (int j = 0; j < state.count; ++j) {
                if (state.journal[j].offset != ref_state.journal[j].offset ||
                    state.journal[j].byte != ref_state.journal[j].byte) {
                    ok = false;
                    break;
                }
            }
        }
        
        if (ok) {
            printf("V1 : VERT (op %d, c='%c')\n", i+1, c_val);
        } else {
            printf("V1 : ROUGE : Différence détectée à l'opération %d (c='%c')\n", i+1, c_val);
            return 1;
        }
    }

    // --- V2 : Scénario « 4d5a » au curseur 0x22 ---
    printf("\n--- V2 : Scénario « 4d5a » au curseur 0x22 ---\n");
    loupe_16_initialiser(&state);
    state.session_open = true;
    state.fill = 64;
    state.view_offset = 32;
    state.cursor = 0x22;
    state.buffer[0] = 0xAA; // Valeur initiale
    loupe_16_saisie(&state, '4');
    loupe_16_saisie(&state, 'd');
    if (state.cursor == 0x23 && state.buffer[0x22 - state.view_offset] == 0x4d && state.sale) {
        printf("V2 : VERT\n");
    } else {
        printf("V2 : ROUGE : Échec du scénario « 4d5a »\n");
        return 1;
    }

    // --- V3 : Rejet ---
    printf("\n--- V3 : Rejet ---\n");
    loupe_16_initialiser(&state);
    // E1 : Sans session
    state.session_open = false;
    if (loupe_16_saisie(&state, 'A') == -4) {
        printf("V3 : VERT (E1: Sans session)\n");
    } else {
        printf("V3 : ROUGE : E1 non détecté\n");
        return 1;
    }

    // E2 : Cellule hors-borne
    loupe_16_initialiser(&state);
    state.session_open = true;
    state.fill = 10;
    state.view_offset = 5;
    state.cursor = 10; // Hors-borne
    if (loupe_16_saisie(&state, 'A') == -3 && state.count == 0) {
        printf("V3 : VERT (E2: Cellule hors-borne)\n");
    } else {
        printf("V3 : ROUGE : E2 non détecté ou journal modifié\n");
        return 1;
    }

    // E3 : Journal plein
    loupe_16_initialiser(&state);
    state.session_open = true;
    state.fill = 64;
    state.view_offset = 0;
    state.count = JOURNAL_ENTRIES;
    for (int i = 0; i < JOURNAL_ENTRIES; ++i) {
        state.journal[i].offset = i;
    }
    if (loupe_16_saisie(&state, 'A') == -3 && state.count == JOURNAL_ENTRIES) {
        printf("V3 : VERT (E3: Journal plein)\n");
    } else {
        printf("V3 : ROUGE : E3 non détecté ou journal corrompu\n");
        return 1;
    }

    // --- V4 : Scénario du repli ---
    printf("\n--- V4 : Scénario du repli ---\n");
    loupe_16_initialiser(&state);
    state.session_open = true;
    state.fill = 64;
    state.cursor = 10;
    // Caractères ignorés
    loupe_16_saisie(&state, 'z');
    loupe_16_saisie(&state, '!');
    loupe_16_saisie(&state, ' ');
    if (state.cursor == 10 && state.nibble_waiting == 0xFF) {
        printf("V4 : VERT (Caractères non-hexa ignorés)\n");
    } else {
        printf("V4 : ROUGE : Caractères non-hexa non ignorés\n");
        return 1;
    }
    // VK_SUPPR
    state.nibble_waiting = 0xA;
    loupe_16_saisie_supprimer(&state);
    if (state.nibble_waiting == 0xFF) {
        printf("V4 : VERT (VK_SUPPR fonctionne)\n");
    } else {
        printf("V4 : ROUGE : VK_SUPPR échoué\n");
        return 1;
    }

    // --- V5 : Falsification refus_quitter ---
    printf("\n--- V5 : Falsification refus_quitter ---\n");
    loupe_16_initialiser(&state);
    state.session_open = true;
    state.fill = 64;
    state.refus_quitter = true; // État initial "falsifié"
    loupe_16_saisie(&state, 'A');
    loupe_16_saisie(&state, 'B');
    if (!state.refus_quitter) {
        printf("V5 : VERT (refus_quitter bien ré-armé)\n");
    } else {
        printf("V5 : ROUGE : refus_quitter n'a PAS été ré-armé\n");
        return 1;
    }

    printf("\nTOUS-LES-VECTEURS-VERTS\n");
    return 0;
}
