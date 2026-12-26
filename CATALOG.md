# Plasma — reusable Blood libraries

Index of canonical library repos. Each directory here is a self-contained, single-homed git repo (tagged `v0.1.0`), consumed by `.Path`/name dep inside this workspace, or by app workspaces that add the repo as a pinned git submodule (a `.Git` dep cannot resolve one-repo-per-library sibling deps). Blood workspace membership lives in `workspace.blood`.

| Repo | Package | Layer | Deps | Status | Contract one-liner |
|---|---|---|---|---|---|
| `geom` | geom | L0 pure | — | v0.2.0 | f64 vec3/mat3/angle/rect math + f32 `Mat4` (column-major, translation/scale/rotations, look_at, perspective (Metal clip z [0,1]) / perspective_gl, mul, transform_point/dir, transpose, inverse, normal_matrix) |
| `cache` | cache | L2 adapter (Fs) | — | v0.1.0 | keyed disk cache: LRU, byte budget, TTL, atomic writes |
| `net` | net | L2 adapter (Process) | — | v0.1.0 | bounded child-process curl HTTP GET with pure argv/classify/retry atoms |
| `png` | png | L1 pure | — | v0.3.0 | PNG <-> RGBA8: decoder (colour types 0/2/3/4/6, sub-byte depths, tRNS for 0/2/3; 16-bit/interlaced typed failures) + deterministic `encode` (8-bit RGBA, zlib, CRC-32, IEND) |
| `tz` | tz | L2 adapter (Fs, Process) | — | v0.2.0 | IANA zone offsets/abbreviations, wall-clock conversion, device zone; `ZoneMoment`/`moment` single-spawn offset+abbr |
| `geodesy` | geodesy | L1 pure | geom | v0.1.0 | lat/lon, bbox, Web Mercator slippy addressing, metres/degrees |
| `overlay` | overlay | L1 pure | geom | v0.1.0 | screen-space label declutter, box/point hit-test, click test |
| `astro` | astro | L1 pure | geom | v0.1.0 | pure ephemeris: time scales, Kepler, frames, Sun/Moon/planets/topocentric, comets (injected), eclipses, B-V colour, sky_state |
| `starcat` | starcat | L1 pure | — | v0.1.0 | packed int16 star-catalog codec (ra/dec/mag/bv quads), lossless encode/decode |
| `micro3d` | micro3d | L1 pure | geom | v0.3.0 | no-GPU 3D: camera, project, near-clip, backface, flat shade, painter sort, mesh/sprite/line emit, unlit/emissive meshes (`Frame.set_unlit` — byte-exact inks), per-corner gradient face inks (`Corners`, `Face.with_gradient`; unlit byte-exact, lit per-corner Lambert, near-clip interpolates corner inks); bench 0.72 ms/frame at 20k tris (gate 16 ms) |
| `osmgeo` | osmgeo | L1 pure | geom, geodesy | v0.1.0 | Overpass QL build/parse, height policy, rings, prism extrusion + roof triangulation (holes), road ribbons, tint |
| `dem` | dem | L1 pure | geodesy, png | v0.1.0 | terrarium decode, elevation sampling, tile covering, horizon ray-march profile, curtain mesh |
| `tiles` | tiles | L2 adapter (Process, Fs) | net, cache, geodesy | v0.1.0 | slippy tile fetch + cache policy, injectable TileSource, raw bytes out (no image format knowledge) |
| `imaging` | imaging | L2 adapter (FFI/ImageIO) | png, ui | v0.1.0 | RGBA decode: PNG via png lib, JPEG/WebP via ImageIO C shim; pkg/ui ImageId upload-handle registry |
| `ui3d` | ui3d | L2 adapter (ui types) | geom, micro3d, ui | v0.3.0 | converts micro3d screen tris/sprites/lines to pkg/ui TriInst preserving painter order (submission order == paint order, verified), carrying per-corner inks (`ink_a/ink_b/ink_c`) for gradient meshes; `mesh_to_inst`/`convert_mesh_tris` apply `MESH_SHARP_FLAGS` to kill AA hairline seams on shared mesh edges |
| `golden` | golden | L2 adapter (WindowHost) | png, ui | v0.1.0 | mean-diff metrics (matches skiesabove compare.py), thresholds/verdicts, JSON report, capture adapter |
| `maptile` | maptile | L3 composite (FS, Process) | geom, geodesy, cache, tiles, png | v0.2.0 | slippy-map view model (fractional zoom viewport, world/screen transforms, pan, zoom-at-anchor/with policy, antimeridian-wrapped tile layout + capped layout, pick lat/lon, split visible bounds) + viewport tile loader (decoded png.Image tiles, missing/bad tracking, corrupt-cache eviction); known issues in `maptile/docs/known-issues.md` |
| `geocode` | geocode | L2 adapter (Process, cache) | net, cache | v0.2.0 | OpenStreetMap Nominatim place search/reverse client (pure URL/UA/request builders, jsonv2 parsers, `net` client with injectable transport + cache-first search) plus keyless ipwho.is IP-location (`ip_locate_url*`/`ip_locate_request`/`parse_ip_locate`/`ip_locate_fetch`/`ip_locate`) |
| `store` | store | L2 adapter (Fs, Env) | — | v0.1.0 | macOS app-support/cache path helpers + atomic small text/JSON document store (read/write_atomic/remove/exists) with typed errors |
| `gauge` | gauge | L1 pure | geom | v0.1.0 | pure 2D instrument geometry: compass dial (ring/ticks/cardinal labels/needle) and linear scale strip (baseline/ticks/labels/marker) as neutral stroke/poly/text primitives |
| `gpu3d` | gpu3d | L2 adapter (FFI/Metal, ui) | geom, png, golden, ui | v0.5.0 | Metal-backed GPU 3D via one ObjC bridge (Blood FFI): offscreen targets (RGBA8 sRGB, RGBA16f), additive/over point clouds as round soft anti-aliased sprites (radial falloff, `colors[3]` is the composited alpha), lit textured meshes (Lambert sun+ambient+hemisphere `Hemi`, per-mesh tint, emissive map, alpha, smoothstep aerial `Fog` pre- or post-light), affine/free-corner UV-subrect textured quads (normal/premultiplied screen blend), wrapped/repeat textures, pure camera/orbit on geom.Mat4, readback→PNG, pkg/ui external-MetalTexture bridge; bench 280k points ~3.1 ms (320–430 fps) @1280×880; known issues in `gpu3d/docs/known-issues.md` |

Root files: `workspace.blood` (member list), `package.lock` (locks pkg/ui v0.0.19 for the `ui`-based libs), `.gitignore`. `_smoke/` is a throwaway consumer package (not a repo) that links all 21 libraries and exercises one facade call per library (`blood test` in `_smoke/`).
