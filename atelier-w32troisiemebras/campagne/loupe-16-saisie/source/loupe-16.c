/* FICHIER: loupe-16.c */
#include <stdint.h>
#include <stdbool.h>
#include <string.h>

#define JOURNAL_ENTRIES 256
#define JOURNAL_ENTRY_SIZE 16
#define JOURNAL_TOTAL_SIZE (JOURNAL_ENTRIES * JOURNAL_ENTRY_SIZE)

typedef struct {
    uint64_t offset;
    uint8_t  byte;
    uint8_t  reserved[7];
} journal_entry_t;

typedef struct {
    journal_entry_t journal[JOURNAL_ENTRIES];
    uint8_t         count;
    bool            session_open;
    bool            sale;
    uint8_t         cursor;
    uint8_t         view_offset;
    uint8_t         fill;
    uint8_t         nibble_waiting;
    uint8_t         buffer[JOURNAL_ENTRY_SIZE];
    bool            refus_quitter;
} loupe_state_t;

static bool is_hex_char(char c) {
    return (c >= '0' && c <= '9') || (c >= 'A' && c <= 'F') || (c >= 'a' && c <= 'f');
}

static char hex_char_to_nibble(char c) {
    if (c >= '0' && c <= '9') return c - '0';
    if (c >= 'A' && c <= 'F') return c - 'A' + 10;
    if (c >= 'a' && c <= 'f') return c - 'a' + 10;
    return 0;
}

int loupe_16_saisie(loupe_state_t* state, char c) {
    if (!state->session_open) {
        return -4;
    }

    if (!is_hex_char(c)) {
        return 0;
    }

    if (state->nibble_waiting == 0xFF) {
        state->nibble_waiting = hex_char_to_nibble(c);
        return 0;
    }

    uint8_t second_nibble = hex_char_to_nibble(c);
    uint8_t byte = (state->nibble_waiting << 4) | second_nibble;

    if (state->cursor >= state->fill) {
        return -3;
    }

    bool entry_exists = false;
    size_t entry_index = 0;
    for (size_t i = 0; i < state->count; ++i) {
        if (state->journal[i].offset == state->cursor) {
            entry_exists = true;
            entry_index = i;
            break;
        }
    }

    if (entry_exists) {
        state->journal[entry_index].byte = byte;
    } else {
        if (state->count >= JOURNAL_ENTRIES) {
            return -3;
        }
        state->journal[state->count].offset = state->cursor;
        state->journal[state->count].byte = byte;
        state->count++;
    }

    if (state->cursor - state->view_offset < JOURNAL_ENTRY_SIZE) {
        state->buffer[state->cursor - state->view_offset] = byte;
    }

    state->sale = true;
    state->refus_quitter = false;

    state->cursor++;
    if (state->cursor >= state->fill) {
        state->cursor = state->fill - 1;
    }

    state->nibble_waiting = 0xFF;
    return 0;
}

int loupe_16_saisie_supprimer(loupe_state_t* state) {
    if (!state->session_open) {
        return -4;
    }

    if (state->nibble_waiting == 0xFF) {
        return 0;
    }

    state->nibble_waiting = 0xFF;
    return 0;
}

void loupe_16_initialiser(loupe_state_t* state) {
    memset(state, 0, sizeof(loupe_state_t));
    state->nibble_waiting = 0xFF;
}
