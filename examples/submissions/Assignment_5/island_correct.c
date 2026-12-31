#include <stdio.h>

#define ROWS 4
#define COLS 5

char grid[ROWS][COLS] = {
    {'1', '1', '0', '0', '0'},
    {'0', '1', '0', '1', '1'},
    {'0', '0', '0', '1', '0'},
    {'1', '0', '0', '0', '1'}
};

int is_visited[ROWS][COLS] = {0};

void find_island(int i, int j, int island_count) {
    if (i < 0 || i >= ROWS || j < 0 || j >= COLS)
        return;
    if (grid[i][j] == '0' || is_visited[i][j] != 0)
        return;

    is_visited[i][j] = island_count;

    for (int di = -1; di <= 1; di++) {
        for (int dj = -1; dj <= 1; dj++) {
            if (di != 0 || dj != 0)
                find_island(i + di, j + dj, island_count);
        }
    }
}

int main(void) {
    int island_count = 0;

    for (int i = 0; i < ROWS; i++) {
        for (int j = 0; j < COLS; j++) {
            if (grid[i][j] == '1' && is_visited[i][j] == 0) {
                island_count++;
                find_island(i, j, island_count);
            }
        }
    }

    printf("Total islands: %d\n", island_count);
    printf("Visited matrix (0 = water/unvisited):\n");
    for (int i = 0; i < ROWS; i++) {
        for (int j = 0; j < COLS; j++)
            printf("%d ", is_visited[i][j]);
        printf("\n");
    }
    return 0;
}
