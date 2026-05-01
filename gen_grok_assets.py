#!/usr/bin/env python3
"""Generate ALL On Demand Handyman site assets via xAI Grok Imagine.
- logo + hero source + 8 before/after images via grok-imagine-image-pro
- 1 hero video via grok-imagine-video (async, ~2-3 min)
"""
import os, sys, json, base64, time, urllib.request
from pathlib import Path

ENV_FILE = Path.home() / "grok-testroom" / ".env"
for line in ENV_FILE.read_text().splitlines():
    if line.startswith("XAI_API_KEY="):
        os.environ["XAI_API_KEY"] = line.split("=", 1)[1].strip().strip('"').strip("'")
        break
API_KEY = os.environ.get("XAI_API_KEY", "")
if not API_KEY:
    sys.exit("XAI_API_KEY not loaded")

REPO = Path.home() / "trades-sites" / "mountain-renovation-repair"
REPO.mkdir(parents=True, exist_ok=True)

# logo.png already in place from real Mountain Renovation site — skip logo gen

HERO_VIDEO_PROMPT = (
    "Cinematic 5-second silent shot. A Treasure Valley Idaho general contractor "
    "(mid-30s, clean-shaven, denim work shirt, faded ball cap, leather tool belt) "
    "walks slowly through a half-finished modern Idaho craftsman home interior at golden hour. "
    "Warm sunlight streams through tall bare windows behind him, dust motes catch the light. "
    "Camera tracks alongside in slow motion, shallow depth of field. He pauses, looks toward a "
    "freshly framed wall, hands on hips, quiet confidence. No on-screen text, no audio. "
    "Magazine-cinematography quality, real not staged."
)

HERO_IMAGE_PROMPT = (
    "Photorealistic cinematic 16:9 wide-angle landscape, late afternoon golden hour. "
    "A Treasure Valley Idaho general contractor (mid-30s, clean-shaven, denim work shirt, faded ball cap, "
    "leather tool belt with hammer and tape measure) standing inside a half-finished modern Idaho "
    "craftsman home — bare studs visible on one wall, sawhorse and stack of fresh lumber in foreground. "
    "Warm sunlight streaming through tall bare windows behind him, dust motes in the air. "
    "Cinematic depth of field, magazine quality, real and capable, NOT staged or corporate."
)

IMAGE_PROMPTS = [
    ("bath-before.jpg",
     "Photorealistic interior photo, square 1:1, of a dated 1980s Idaho hall bathroom. "
     "Builder-grade beige floor tile with darker stained grout, almond toilet, oak vanity with cultured-marble "
     "integrated sink top, gold-tone faucet and towel bar, fluorescent vanity bar over a builder mirror with "
     "brass frame, beige walls, shower-tub combo with sliding glass doors and mineral stains, builder-grade trim. "
     "Cluttered vanity counter with old toothbrushes and an electric razor. Cold flat lighting, slight haze. "
     "Wide shot. Dated, worn, NOT modern."),
    ("bath-after.jpg",
     "Photorealistic interior photo, square 1:1, of a finished spa-grade Treasure Valley bathroom remodel. "
     "Same room footprint and camera angle as the before. Floor-to-ceiling white subway tile walk-in shower "
     "with matte-black niche shelf, rain-head fixture and frameless glass door, walnut floating vanity with "
     "white quartz top and undermount sink, brass faucet and drawer pulls, large round mirror, recessed "
     "ceiling lights plus a single matte-black wall sconce, honeycomb matte-gray floor tile, white toilet with "
     "concealed tank. Plants on the vanity, neutral linen towels. Bright natural daylight from a larger window. "
     "Magazine quality, beautifully styled."),

    ("kitchen-before.jpg",
     "Photorealistic interior photo, square 1:1, of a dated 1990s suburban Idaho kitchen. "
     "Honey oak cabinets with brass cup pulls, beige cracked laminate counters, fluorescent overhead box light "
     "with yellowed plastic cover, white refrigerator covered in magnets, white tile floor with stained grout, "
     "builder-grade single-pane window with cheap aluminum blinds, almond-colored electric range, beige walls. "
     "Cluttered counter — old coffee maker, paper towels, stacks of mail. Cold mid-day fluorescent lighting, "
     "slightly hazy worn atmosphere. Wide-angle eye-level perspective. Worn, dated, lived-in, NOT modern."),
    ("kitchen-after.jpg",
     "Photorealistic interior photo, square 1:1, of a finished modern Treasure Valley kitchen remodel. "
     "Same room footprint as the before, same camera angle. White shaker upper cabinets, navy blue shaker "
     "lower cabinets, large center island with white quartz waterfall counter, matte-black drawer pulls and "
     "faucet, three brass dome pendant lights overhead, wide-plank oak hardwood floor, stainless built-in "
     "panel-ready refrigerator and double oven, large window with no blinds, floating walnut shelves with plants, "
     "ceramic vase with eucalyptus on the island. Bright natural afternoon light, warm magazine-quality finish."),

    ("addition-before.jpg",
     "Photorealistic exterior photo, square 1:1 wide shot, of a modest single-story 1970s Idaho craftsman "
     "house from the front-three-quarter angle. Tan vinyl siding, dark brown trim, asphalt-shingle roof, small "
     "front porch, mature shade tree to the side, neatly mowed lawn. Cloudless Idaho afternoon sky. "
     "Standard, ordinary suburban home — single story, no second floor, NOT remodeled or expanded."),
    ("addition-after.jpg",
     "Photorealistic exterior photo, square 1:1 wide shot, of the SAME 1970s Idaho craftsman house from the "
     "exact same front-three-quarter angle, but now with a seamless second-story addition built on top. "
     "The new second floor matches the original tan siding and dark trim perfectly — same materials, same "
     "roofline pitch — looking like it was always part of the house. Two new dormer windows on the second "
     "story, fresh paint throughout, refreshed front porch with new craftsman columns. Same shade tree, same "
     "lawn. Late-afternoon golden hour, magazine-quality architectural photo. Beautifully matched, NOT obvious "
     "as an addition."),

    ("newbuild-before.jpg",
     "Photorealistic exterior photo, square 1:1 wide shot, of an empty residential building lot in suburban "
     "Treasure Valley Idaho. Bare graded dirt with a few stakes and string lines marking the foundation footprint, "
     "construction materials stacked in the corner — fresh lumber, bundles of rebar, a portable toilet — survey "
     "flags, a contractor's pickup truck partially visible at the edge of frame. Mature trees in the background, "
     "blue Idaho sky. Empty lot, ready to build, NOT a finished house."),
    ("newbuild-after.jpg",
     "Photorealistic exterior photo, square 1:1 wide shot, of a finished custom modern-craftsman home built "
     "on the same lot. Two-story home with white board-and-batten siding, dark charcoal-gray standing-seam "
     "metal accent roof over the front porch, black-framed windows, wide cedar front door, oversized two-car "
     "garage with carriage-style doors, fresh sod lawn, paver walkway leading to the porch, a few young trees, "
     "evening warm window glow from inside. Late-afternoon golden hour, magazine-quality architectural photo. "
     "Beautifully designed Idaho new-build."),
]

def post(url, body):
    req = urllib.request.Request(
        url, data=json.dumps(body).encode(),
        headers={"Authorization": f"Bearer {API_KEY}", "Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=180) as r:
        return json.loads(r.read())

def get(url):
    req = urllib.request.Request(url, headers={"Authorization": f"Bearer {API_KEY}"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read())

def gen_image(prompt, fname):
    t0 = time.time()
    try:
        r = post("https://api.x.ai/v1/images/generations", {
            "model": "grok-imagine-image-pro",
            "prompt": prompt,
            "response_format": "b64_json",
        })
        img = base64.b64decode(r["data"][0]["b64_json"])
        out = REPO / fname
        out.write_bytes(img)
        print(f"  ✓ {fname:24s} {out.stat().st_size:>9,d} bytes  {time.time()-t0:.1f}s")
        return True
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", errors="replace")[:300]
        print(f"  ✗ {fname:24s} HTTP {e.code}  {body}")
        return False
    except Exception as e:
        print(f"  ✗ {fname:24s} ERR  {e}")
        return False

def submit_video(prompt):
    r = post("https://api.x.ai/v1/videos/generations", {
        "model": "grok-imagine-video",
        "prompt": prompt,
    })
    return r.get("request_id") or r.get("id") or r

def poll_video(req_id, timeout=600):
    t0 = time.time()
    last = ""
    while time.time() - t0 < timeout:
        r = get(f"https://api.x.ai/v1/videos/{req_id}")
        status = r.get("status", "pending")
        progress = r.get("progress", 0)
        msg = f"video: {status} {progress}%  ({int(time.time()-t0)}s)"
        if msg != last:
            print(f"    {msg}")
            last = msg
        if status == "done":
            v = r.get("video") or {}
            return v.get("url") or r.get("url") or r.get("video_url")
        if status in ("failed", "error"):
            raise RuntimeError(f"video failed: {r}")
        time.sleep(8)
    raise TimeoutError("video polling timeout")

# Step 1: kick off video generation (async)
print("STEP 1: Submit hero video request (async)…")
try:
    vreq = submit_video(HERO_VIDEO_PROMPT)
    print(f"  request_id: {vreq}")
except urllib.error.HTTPError as e:
    body = e.read().decode("utf-8", errors="replace")[:400]
    sys.exit(f"video submit FAILED: HTTP {e.code} — {body}")

# Step 2: generate all images while video runs (logo NOT generated — real one in place)
print("\nSTEP 2: Generate images…")
gen_image(HERO_IMAGE_PROMPT, "hero-source.jpg")
for fname, prompt in IMAGE_PROMPTS:
    gen_image(prompt, fname)

# Step 3: poll video
print("\nSTEP 3: Wait for video…")
video_url = poll_video(vreq)

# Step 4: download raw video → save directly as hero.mp4 (no upscale)
print("\nSTEP 4: Download video…")
raw_path = REPO / "hero.mp4"
urllib.request.urlretrieve(video_url, raw_path)
print(f"  saved {raw_path} ({raw_path.stat().st_size:,} bytes)")

print("\nALL DONE. Next: alpha logo, build og.jpg, deploy.")
