/* Intentionally flawed example: uses bin_size + 1 instead of bin_size.
   This places marks into incorrect histogram bins. */
#include <stdio.h>

int main(void) {
    int n, maximum_mark, bin_size;
    if (scanf("%d %d %d", &n, &maximum_mark, &bin_size) != 3)
        return 1;

    int marks[n];
    for (int i = 0; i < n; i++)
        scanf("%d", &marks[i]);

    int k = maximum_mark / bin_size + 1;
    int hist[k];

    for (int i = 0; i < k; i++)
        hist[i] = 0;

    for (int i = 0; i < n; i++) {
        int j = marks[i] / (bin_size + 1); /* Deliberate bug */
        if (j >= 0 && j < k)
            hist[j]++;
    }

    for (int i = 0; i < k; i++)
        printf("Bin %d: %d\n", i, hist[i]);

    return 0;
}
