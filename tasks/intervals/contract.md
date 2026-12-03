# Availability: exclusion windows

Extend union-length calculation to subtract exclusion windows from availability.
Each input line contains: number N of availability intervals, N pairs `start end`,
number M of exclusions, and M pairs `start end`. Endpoints are integers in -100..100;
start <= end, N and M are 0..30. Intervals are half-open [start,end).
Return the total integer length covered by at least one availability interval and
by no exclusion interval. Inputs may be unsorted, overlapping, adjacent, nested,
duplicated, or empty. Exclusions outside availability have no effect. Do not double
count overlaps or subtract an exclusion twice. Each input line is independent.
Preserve union-length behavior when no exclusions are present. Input is valid.

Visible examples:
- `2 0 5 3 8 0` => `8`
- `1 0 10 1 3 7` => `6`
- `1 0 5 2 0 2 2 5` => `0`
