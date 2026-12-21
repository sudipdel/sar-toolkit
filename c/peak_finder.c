#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>

/*
 * peak_finder.c - Find strongest peak index and value in a 1D CSV profile.
 * Accepts either single-column ("value") or two-column ("x,value") CSV rows.
 * Skips blank lines and non-numeric header lines automatically.
 */
int main(int argc, char *argv[]) {
    if (argc < 2) {
        fprintf(stderr, "Usage: %s <profile.csv>\n", argv[0]);
        return 1;
    }

    FILE *fp = fopen(argv[1], "r");
    if (!fp) {
        fprintf(stderr, "Error: cannot open '%s'\n", argv[1]);
        return 1;
    }

    char line[256];
    long idx = 0;
    long best_idx = -1;
    double best_val = -INFINITY;

    while (fgets(line, sizeof(line), fp) != NULL) {
        char *comma = strchr(line, ',');
        char *val_str = comma ? (comma + 1) : line;
        char *endptr = NULL;
        double val = strtod(val_str, &endptr);

        /* Skip header or blank lines where no number was parsed */
        if (endptr == val_str || !isfinite(val)) {
            continue;
        }

        if (best_idx < 0 || val > best_val) {
            best_val = val;
            best_idx = idx;
        }
        idx++;
    }

    fclose(fp);
    if (best_idx < 0) {
        fprintf(stderr, "Error: no numeric samples found in '%s'\n", argv[1]);
        return 1;
    }

    printf("%ld,%.8f\n", best_idx, best_val);
    return 0;
}
