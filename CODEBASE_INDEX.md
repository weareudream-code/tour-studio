# Codebase Index
> 2026-11-29 · 70 files · ~89.0k tokens total
>
> **How to use:** Read this file first. Navigate to the exact file you need,
> then read only that file. Do not read entire directories.

## Source

**kit/**
- `get_assets.py` — Download the free Poly Haven furniture, textures and sky used by scene/build_template.py. · dl

**kit/pano/**
- `cube.py` — dir2uv, sample, to_cube, to_pano
- `ext_atlas.py` — Sharpen each photo-real view with the free Real-ESRGAN model and pack them into one atlas per spot, plus ext_photo.json.
- `ext_textures.py` — Cut seamless tiling textures out of the photo-real views (free, local). usage: python make_tex.py <shots dir> <out dir> · seamless
- `finalize.py` — Turn AI-edited cube faces into a seamless 8K 360.
- `matchpano.py` — Make a raw Blender 360 (hallway etc.) match the AI rooms' colours. · load
- `pano8k.py` — faces_dir, build
- `patch_region.py` — Paste a fixed re-render region into a finished AI 360 (e.g. after cooktop.py changed the stove).
- `persp.py` — view
- `seamfix.py` — proj, fix, feather
- `upscale.py` — Free AI sharpening (Real-ESRGAN, CPU). usage: python3 upscale.py in.png out.png [--model general|plus] [--scale 2|4]

**kit/photos/**
- `kenburns.py` — Free listing video from photos: slow push-in/pan on each photo with crossfades, 1080p H.264.

**kit/qa/**
- `shoot.js` — QA screenshots of the walk page from many spots. Serve the page folder first: (cd site && python3 -m http.server 8766 &)

**kit/scene/**
- `bake_export.py` — is_arch, outside
- `build_template.py` — tex_mat, bump, flat, box, wall, poly, place, sofa +2
- `cooktop.py`
- `extra_pano.py`
- `gpu.py` — Pick the fastest Cycles device: Metal (Apple Silicon), OptiX/CUDA (NVIDIA), else CPU. Override with CYCLES_DEVICE=CPU. · use_best_device
- `render.py`

**kit/web/**
- `hud_patch.py` — Walk page HUD: no Photo-real switch (always photo-real), and a smaller title card on phones.
- `slim_patch.py` — Lighter walk page: Draco-compressed model (decoded in the browser) and WebP photos.
- `tour_patch.py` — patch

**studio/**
- `server.py` — segs, doc_file, col_dir, merge, read_json, write_json, page, H
- `shim.js` — Local stand-in for claude.ai's page capabilities (db, assets, user), backed by studio/server.py.

## Config
- `db/agents/the-ando-group-kype.json`
- `db/agents/tracy-b-do.json`
- `db/projects/1803-palo-duro-rd-austin-oloy.json`
- `db/projects/1803-palo-duro-rd-austin-oloy/files/4a5d3dd4baa4.json`
- `db/projects/1803-palo-duro-rd-austin-oloy/outputs/sharpen-living.json`
- `db/projects/1803-palo-duro-rd-austin-oloy/outputs/sharpen-pool.json`
- `db/projects/1803-palo-duro-rd-austin-oloy/outputs/sharpen-powder.json`
- `db/projects/1803-palo-duro-rd-austin-oloy/outputs/sharpen-primary-bed.json`
- `db/projects/1803-palo-duro-rd-austin-oloy/outputs/sharpen-primary-shower.json`
- `db/projects/1803-palo-duro-rd-austin-oloy/outputs/sharpen-primary-tub.json`
- `db/projects/1803-palo-duro-rd-austin-oloy/outputs/sharpen-primary-vanity.json`
- `db/projects/1803-palo-duro-rd-austin-oloy/outputs/sharpen-stairs.json`
- `db/projects/1803-palo-duro-rd-austin-oloy/outputs/sharpen-upstairs-nook.json`
- `db/projects/4668-cleland-ave.json`
- `db/projects/4668-cleland-ave/files/plan.json`
- `db/projects/4668-cleland-ave/outputs/blender-360.json`
- `db/projects/4668-cleland-ave/outputs/blender-plan.json`
- `db/projects/4668-cleland-ave/outputs/sharp1.json`
- `db/projects/4668-cleland-ave/outputs/stage-bed2.json`
- `db/projects/4668-cleland-ave/outputs/stage-dining.json`
- `db/projects/4668-cleland-ave/outputs/stage-living.json`
- `db/projects/4668-cleland-ave/outputs/stage-primary.json`
- `db/projects/4668-cleland-ave/outputs/tour-360.json`
- `db/projects/4668-cleland-ave/outputs/tour-link.json`
- `db/projects/4668-cleland-ave/outputs/video-ai.json`
- `db/projects/4668-cleland-ave/outputs/video-photo.json`
- `db/projects/4668-cleland-ave/outputs/walk-link.json`
- `media/4668-cleland-ave/exterior/ext_photo.json`
- `media/4668-cleland-ave/exterior/views.json`
- `package.json`

## Docs
- `.claude/skills/house-tour-builder/SKILL.md`
- `CLAUDE.md`
- `README.md`

---
*Index: ~1.2k tokens · Full codebase: ~89.0k tokens · Saves ~99%*
