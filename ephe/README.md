Swiss Ephemeris data files (Astrodienst AG), 1800–2399 CE:

- `sepl_18.se1` — Sun and planets
- `semo_18.se1` — Moon

`app.py` points Swiss at this folder. With the files present every position comes
from the JPL-based ephemeris (response field `"ephemeris_files": "swieph"`); if they
are missing Swiss falls back to its built-in Moshier approximation (`"moshier"`),
which is up to about 3 arcseconds off for the Moon.

sha256:
- sepl_18.se1  20c69631d1e5d9af4a1eb7fca265bf777fe2d532bcd99e6b1660838edf5d0e11
- semo_18.se1  fc8c8648b992c17408dfe572884e54c2e963410077222ccbd0e4b84f8312617c

The Swiss Ephemeris (library and data files) is licensed by Astrodienst under the
AGPL or a paid professional licence — see https://www.astro.com/swisseph/.
