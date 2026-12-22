"""Counterexample for the color-only extraction in the published 1px pilot.

Synthetic input only; this is NOT a model render or a quality metric. A positive
result means the algorithm would select isolated pixels as if they were motifs.
"""
import numpy as np

image = np.empty((64, 64, 3), dtype=float)
image[:] = (0.30, 0.41, 0.27)
for y in range(4, 60, 8):
    for x in range(4, 60, 8):
        image[y, x] = (0.85, 0.80, 0.15)
r, g, b = image[:, :, 0], image[:, :, 1], image[:, :, 2]
selected = (r > 0.50) & (g > 0.47) & ~(b > 0.60) & ((r - b) > 0.12)
padded = np.pad(selected, 1)
neighbors = np.zeros_like(selected, dtype=int)
for dy in (-1, 0, 1):
    for dx in (-1, 0, 1):
        if dx or dy:
            neighbors += padded[1 + dy:65 + dy, 1 + dx:65 + dx]
assert int(selected.sum()) == 49
assert int((selected & (neighbors == 0)).sum()) == 49
print('COUNTEREXAMPLE: 49 isolated yellow synthetic pixels selected, 49 isolated pixels passed through.')
