/*
 * min_circuit.c: the smallest circuit of two-input AND and OR gates that computes a target on a set of rows.
 *
 * A row is one input assignment that matters. Every function is a column of bits, one per row, so a function
 * that only has to be right on some layers is handled by leaving the other rows out.
 *
 * The search tries s = smin, smin+1, ... gates and stops at the first s with a circuit, so the answer is exact
 * as long as every smaller s was searched to the end. It only visits circuits in one normal form. Each rule
 * below is met by some smallest circuit, so no smallest size is missed:
 *   1. no gate is constant on the rows, repeats an input or an earlier gate, or already equals the target;
 *   2. every gate but the last feeds a later gate (cut when more gates are unused than can still be used up);
 *   3. gates are listed by rising key (larger operand, smaller operand, AND before OR). Picking, at every step,
 *      the ready gate with the smallest key gives such an order for any circuit;
 *   4. the first gate's operand pair comes from a list given by the caller (one pair per orbit of the target's
 *      symmetries, the smallest of its orbit; all pairs when no symmetry is claimed).
 *
 * Build:  gcc -O2 -DW=1 -o min_circuit min_circuit.c      (W = number of 64-bit words per column)
 * Input (text, on stdin):
 *   m R                 number of inputs, number of rows (R <= 64*W)
 *   m lines             each input as R characters 0/1
 *   1 line              the target as R characters 0/1
 *   p                   number of allowed first pairs
 *   p lines             "u v" with u < v, input numbers from 0
 *   smin smax           gate counts to try
 * Output: "SIZE s" and the gates, or "NONE smax" when no circuit with at most smax gates exists.
 */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#ifndef W
#define W 1
#endif
#define MAX_FUNCTIONS 48
#define MAX_PAIRS 2048

typedef uint64_t u64;

static u64 fn[MAX_FUNCTIONS][W];
static int gate_u[MAX_FUNCTIONS], gate_v[MAX_FUNCTIONS], gate_op[MAX_FUNCTIONS];
static int used[MAX_FUNCTIONS];
static u64 target[W], all_rows[W];
static int inputs, total_gates;
static int first_u[MAX_PAIRS], first_v[MAX_PAIRS], first_pairs;
static unsigned long long nodes;

static inline void combine(u64 *out, const u64 *a, const u64 *b, int op) {
    for (int i = 0; i < W; i++) out[i] = op ? (a[i] | b[i]) : (a[i] & b[i]);
}

static inline int same(const u64 *a, const u64 *b) {
    for (int i = 0; i < W; i++) if (a[i] != b[i]) return 0;
    return 1;
}

static inline int is_zero(const u64 *a) {
    for (int i = 0; i < W; i++) if (a[i]) return 0;
    return 1;
}

static inline int seen_before(const u64 *f, int count) {
    for (int i = 0; i < count; i++) if (same(f, fn[i])) return 1;
    return 0;
}

static inline int is_unused_gate(int index) { return index >= inputs && !used[index]; }

static int try_last(int count, int u, int v) {
    u64 f[W];
    for (int op = 0; op < 2; op++) {
        combine(f, fn[u], fn[v], op);
        if (same(f, target)) {
            gate_u[count] = u; gate_v[count] = v; gate_op[count] = op;
            return 1;
        }
    }
    return 0;
}

/* placed: gates so far. unused: gates so far that feed nothing yet. (pv, pu, pop): key of the newest gate. */
static int search(int placed, int unused, int pv, int pu, int pop) {
    int count = inputs + placed;
    int left = total_gates - placed;
    nodes++;

    if (left == 1) {
        if (placed == 0) {
            for (int i = 0; i < first_pairs; i++) if (try_last(count, first_u[i], first_v[i])) return 1;
            return 0;
        }
        int newest = count - 1;
        if (unused == 1) {
            for (int u = 0; u < newest; u++) if (try_last(count, u, newest)) return 1;
            return 0;
        }
        for (int u = inputs; u < newest; u++) if (!used[u]) return try_last(count, u, newest);
        return 0;
    }

    u64 f[W];
    if (placed == 0) {
        for (int i = 0; i < first_pairs; i++) {
            int u = first_u[i], v = first_v[i];
            for (int op = 0; op < 2; op++) {
                combine(f, fn[u], fn[v], op);
                if (is_zero(f) || same(f, all_rows) || same(f, target) || seen_before(f, count)) continue;
                memcpy(fn[count], f, sizeof f);
                gate_u[count] = u; gate_v[count] = v; gate_op[count] = op;
                used[u]++; used[v]++;
                if (search(1, 1, v, u, op)) return 1;
                used[u]--; used[v]--;
            }
        }
        return 0;
    }

    for (int v = pv; v < count; v++) {
        int v_frees = is_unused_gate(v);
        for (int u = (v == pv ? pu : 0); u < v; u++) {
            int now_unused = unused + 1 - v_frees - is_unused_gate(u);
            if (now_unused > left) continue;
            for (int op = (v == pv && u == pu ? pop + 1 : 0); op < 2; op++) {
                combine(f, fn[u], fn[v], op);
                if (is_zero(f) || same(f, all_rows) || same(f, target) || seen_before(f, count)) continue;
                memcpy(fn[count], f, sizeof f);
                gate_u[count] = u; gate_v[count] = v; gate_op[count] = op;
                used[u]++; used[v]++;
                if (search(placed + 1, now_unused, v, u, op)) return 1;
                used[u]--; used[v]--;
            }
        }
    }
    return 0;
}

static void read_column(u64 *column, int rows) {
    static char line[64 * W + 8];
    if (scanf("%s", line) != 1 || (int)strlen(line) != rows) { fprintf(stderr, "bad column\n"); exit(2); }
    memset(column, 0, sizeof(u64) * W);
    for (int j = 0; j < rows; j++) {
        if (line[j] == '1') column[j / 64] |= (u64)1 << (j % 64);
        else if (line[j] != '0') { fprintf(stderr, "bad character in column\n"); exit(2); }
    }
}

int main(void) {
    int rows, smin, smax;
    if (scanf("%d %d", &inputs, &rows) != 2 || rows > 64 * W || inputs < 1 || inputs > 24) {
        fprintf(stderr, "bad header\n"); return 2;
    }
    for (int i = 0; i < inputs; i++) read_column(fn[i], rows);
    read_column(target, rows);
    for (int j = 0; j < rows; j++) all_rows[j / 64] |= (u64)1 << (j % 64);
    if (scanf("%d", &first_pairs) != 1 || first_pairs < 1 || first_pairs > MAX_PAIRS) {
        fprintf(stderr, "bad pair count\n"); return 2;
    }
    for (int i = 0; i < first_pairs; i++) {
        if (scanf("%d %d", &first_u[i], &first_v[i]) != 2 || first_u[i] < 0 || first_u[i] >= first_v[i]
            || first_v[i] >= inputs) { fprintf(stderr, "bad pair\n"); return 2; }
    }
    if (scanf("%d %d", &smin, &smax) != 2 || smin < 0 || smax + inputs >= MAX_FUNCTIONS) {
        fprintf(stderr, "bad size range\n"); return 2;
    }

    if (is_zero(target) || same(target, all_rows)) { printf("CONSTANT\n"); return 0; }
    for (int i = 0; i < inputs; i++) if (same(target, fn[i])) { printf("SIZE 0\ninput %d\n", i); return 0; }

    for (total_gates = (smin < 1 ? 1 : smin); total_gates <= smax; total_gates++) {
        memset(used, 0, sizeof used);
        nodes = 0;
        int found = search(0, 0, -1, -1, -1);
        fprintf(stderr, "s=%d nodes=%llu %s\n", total_gates, nodes, found ? "found" : "none");
        if (found) {
            printf("SIZE %d\n", total_gates);
            for (int g = inputs; g < inputs + total_gates; g++)
                printf("%d %s %d %d\n", g, gate_op[g] ? "OR" : "AND", gate_u[g], gate_v[g]);
            return 0;
        }
    }
    printf("NONE %d\n", smax);
    return 0;
}
