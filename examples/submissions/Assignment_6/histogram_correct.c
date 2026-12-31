#include <stdio.h>

int main(void) {
    int n, maximum_mark, bin_size;

    if (scanf("%d %d %d", &n, &maximum_mark, &bin_size) != 3)
        return 1;
    if (n < 0 || maximum_mark < 0 || bin_size <= 0)
        return 1;

    int marks[n > 0 ? n : 1];
    for (int i = 0; i < n; i++) {
        if (scanf("%d", &marks[i]) != 1)
            return 1;
        if (marks[i] < 0 || marks[i] > maximum_mark)
            return 1;
    }

    int k = maximum_mark / bin_size + 1;
    int hist[k];

    for (int i = 0; i < k; i++)
        hist[i] = 0;

    for (int i = 0; i < n; i++) {
        int j = marks[i] / bin_size;
        hist[j]++;
    }

    for (int i = 0; i < k; i++)
        printf("Bin %d: %d\n", i, hist[i]);

    return 0;
}
