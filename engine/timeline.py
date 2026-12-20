"""
Era Overlay continuous timeline: turns a story's dated beats into the map's state at any moment.

Each beat is a dated keyframe ("datetime": "1815-06-18T13:30", or a date alone). During beat i the film
plays the stretch of history from beat i-1 up to beat i: the clock ticks, troops march, figures fall,
arrows grow, captions fade in, while the narrator tells beat i's point. Then the beat briefly holds.

Story keys used here (all optional except coordinates/ids):
  beat.datetime            ISO date or date-time of the moment the beat describes
  beat.callouts[]          {text, detail, coordinates}: caption placed on the map near the event
  beat.markers[]           {coordinates, label?}: battle marker (crossed swords + date) that stays for the rest of the film
  beat.vectors[].route     true: a glowing dashed route trail draws itself with the arrow and stays for the rest of the film
  beat.stamp               {name, coordinates, detail?, approx?}: location stamp (pin, name, lat/long) as the camera lands
  beat.portrait.anchor     [lon, lat]: the portrait card sits beside that place, linked by a line, instead of on the left
  beat.dead_ground         true: amber hatching on the slope the crest cannot see (meta.sightlines; engine/terrain_sight.py)
  beat.profile             {from, to, label, stage: "crest"|"dead"}: ridge profile panel computed from the elevation data
  faction.strength         starting strength in men; the legend then shows the live "about N" figure
  faction.lost_numeric     null = rises smoothly in time between the documented totals around it
"""
import copy
import math
import random
from datetime import datetime

LEAD_IN = 1.6   # seconds at the start of each beat in which the clock runs to the new time
FIGURE_KEYS = ("active_squares", "garrison_squares", "lost_sickness_squares", "lost_battle_squares")
WEEKDAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September",
          "October", "November", "December"]


def _parse(s):
    return datetime.fromisoformat(s), "T" in s


def _fmt_time(dt):
    h = dt.hour % 12 or 12
    m = dt.minute                      # exact minutes, so documented times (e.g. 4:31 p.m.) read correctly
    return f"{h}:{m:02d} {'a.m.' if dt.hour < 12 else 'p.m.'}"


def clock_labels(story, dt, show_time):
    """Main and sub clock lines: '18 June 1815' / 'Sunday · 1:35 p.m.' (hour-scale films) or 'Day 23' (campaigns)."""
    main = f"{dt.day} {MONTHS[dt.month - 1]} {dt.year}"
    start = story["_t0"]
    if story["meta"].get("day_label"):
        # e.g. "Day {n} of the full-scale invasion", counted from meta.day_one (default: the first beat)
        one = datetime.fromisoformat(story["meta"].get("day_one", start.date().isoformat()))
        if dt.date() < one.date():
            return main, story["meta"].get("day_zero_label", "The eve of the invasion")
        n = (dt.date() - one.date()).days + 1
        return main, story["meta"]["day_label"].format(n=f"{n:,}")
    if story["_hourly"]:
        # meta "clock_suffix" (Six-Day War, Dec 2026: "Israel time") names the clock when the sides kept different ones
        suffix = f" {story['meta']['clock_suffix']}" if story["meta"].get("clock_suffix") else ""
        sub = f"{WEEKDAYS[dt.weekday()]} · {_fmt_time(dt)}{suffix}" if show_time else WEEKDAYS[dt.weekday()]
    else:
        sub = f"Day {(dt.date() - start.date()).days + 1}"
    return main, sub


def prepare_story(story):
    """Fills derived fields once per run: parsed datetimes, smoothly interpolated loss totals, fallen-figure drops."""
    beats = story["beats"]
    if not all("datetime" in b for b in beats):
        story["_timeline"] = False
        return story
    story["_timeline"] = True
    for b in beats:
        b["_dt"], b["_has_time"] = _parse(b["datetime"])
        # beat key "hide_time" (Six-Day War, Dec 2026): the hour only orders the beat among its neighbours (an event
        # the sources date but do not time, e.g. "that morning"); the clock and markers show the date alone
        b["_hide_time"] = bool(b.get("hide_time"))
        if b["_hide_time"]:
            b["_has_time"] = False
    story["_t0"] = beats[0]["_dt"]
    # Hour-and-minute clock for films spanning up to a week (story meta "clock": "hours" or "days" overrides)
    style = story["meta"].get("clock")
    story["_hourly"] = style == "hours" or (style != "days" and (beats[-1]["_dt"] - beats[0]["_dt"]).total_seconds() <= 7 * 86400)

    # Loss totals left null rise linearly in time between the documented values around them
    for b in beats:
        for f in b.get("factions", []):
            f["_documented"] = f.get("lost_numeric") is not None
    names = {f["name"] for b in beats for f in b.get("factions", [])}
    for name in names:
        rows = [(b["_dt"], f) for b in beats for f in b.get("factions", []) if f["name"] == name]
        known = [(t, f["lost_numeric"]) for t, f in rows if f.get("lost_numeric") is not None]
        if not known:
            continue
        for t, f in rows:
            if f.get("lost_numeric") is not None:
                continue
            before = [k for k in known if k[0] <= t]
            after = [k for k in known if k[0] >= t]
            if before and after and after[0][0] != before[-1][0]:
                (t0, v0), (t1, v1) = before[-1], after[0]
                f["lost_numeric"] = int(round(v0 + (v1 - v0) * (t - t0).total_seconds() / (t1 - t0).total_seconds()))
            else:
                f["lost_numeric"] = (before[-1] if before else after[0])[1]
            # A total carried unchanged from a documented value is itself documented
            if before and (not after or after[0][1] == before[-1][1]):
                f["_documented"] = True

    # Fallen figures are left on the ground near where each corps was when it lost them. For each corps we keep:
    # its full size in figures, the planned cumulative losses at every beat (which corps fought when), and an
    # ordered list of ground spots. At render time the number of fallen figures is derived from the loss counters.
    plan = [{} for _ in beats]
    init, faction_of, sites = {}, {}, {}
    for i, b in enumerate(beats):
        for c in b.get("corps", []):
            cid = c["id"]
            lost = int(c.get("lost_battle_squares", 0)) + int(c.get("lost_sickness_squares", 0))
            total = int(c.get("active_squares", 0)) + int(c.get("garrison_squares", 0)) + lost
            init[cid] = max(init.get(cid, 0), total)
            faction_of[cid] = c.get("faction", "primary")
            prev_lost = max([p.get(cid, 0) for p in plan[:i]] or [0])
            rng = random.Random(f"{cid}-{i}")
            for k in range(max(0, lost - prev_lost)):
                ang, r = rng.uniform(0, 2 * math.pi), rng.uniform(1.0, 1.45)
                sites.setdefault(cid, []).append({"x": c["coordinates"][0] + math.cos(ang) * 0.0055 * r,
                                                  "y": c["coordinates"][1] + math.sin(ang) * 0.0032 * r, "kind": "battle"})
            plan[i][cid] = max(prev_lost, lost)
    for i in range(1, len(plan)):                       # corps that left the map keep their planned losses
        for cid, v in plan[i - 1].items():
            plan[i].setdefault(cid, v)
    story["_plan"], story["_init"], story["_faction_of"], story["_sites"] = plan, init, faction_of, sites
    return story


def _allocate(total, weights, caps):
    """Splits `total` whole figures across corps in proportion to `weights` (largest remainder), within caps."""
    keys = [k for k in weights if caps.get(k, 0) > 0]
    out = {k: 0 for k in weights}
    w_sum = sum(max(0.0, weights[k]) for k in keys)
    if total <= 0 or not keys:
        return out
    if w_sum <= 0:
        w_sum, weights = float(len(keys)), {k: 1.0 for k in keys}
    exact = {k: total * max(0.0, weights[k]) / w_sum for k in keys}
    for k in keys:
        out[k] = min(caps[k], int(exact[k]))
    left = total - sum(out.values())
    for k in sorted(keys, key=lambda k: exact[k] - int(exact[k]), reverse=True) * 3:
        if left <= 0:
            break
        if out[k] < caps[k]:
            out[k] += 1
            left -= 1
    return out


def _sync_fallen(story, s, i, clock):
    """Fallen figures follow the loss counters exactly: each side shows round(losses / unit scale) fallen
    figures, shared out across its corps by which of them were fighting at this point in the story."""
    scale = float(story["meta"].get("unit_scale", 2000))
    plan, init, faction_of, sites = story["_plan"], story["_init"], story["_faction_of"], story["_sites"]
    prev_plan = plan[i - 1] if i > 0 else {}
    trail = []
    by_faction = {}
    for cid in plan[i]:
        by_faction.setdefault(faction_of[cid], []).append(cid)
    fallen = {}
    for fac in s.get("factions", []):
        ids = by_faction.get(fac.get("faction"), [])
        total = int(round(fac.get("lost_numeric", 0) / scale))
        weights = {cid: prev_plan.get(cid, 0) + (plan[i].get(cid, 0) - prev_plan.get(cid, 0)) * clock for cid in ids}
        if sum(weights.values()) <= 0:
            weights = {cid: plan[-1].get(cid, 0) for cid in ids}
        fallen.update(_allocate(total, weights, {cid: init[cid] for cid in ids}))
    for cid, n in fallen.items():
        spots = sites.get(cid, [])
        while len(spots) < n:                           # more fallen than planned spots: add nearby ones
            base = spots[-1] if spots else {"x": 0, "y": 0, "kind": "battle"}
            rng = random.Random(f"{cid}-extra-{len(spots)}")
            spots.append({"x": base["x"] + rng.uniform(-0.003, 0.003), "y": base["y"] + rng.uniform(-0.002, 0.002),
                          "kind": "battle"})
        trail += spots[:n]
    for c in s.get("corps", []):
        c["active_squares"] = max(0, init.get(c["id"], 0) - int(c.get("garrison_squares", 0)) - fallen.get(c["id"], 0))
        c["lost_battle_squares"] = 0
        c["lost_sickness_squares"] = 0
    s["trail"] = trail


def _active_str(fac):
    if "strength" in fac:
        left = max(0, fac["strength"] - fac.get("lost_numeric", 0))
        return f"about {int(round(left / 1000.0)) * 1000:,}"
    return fac.get("active_str", "")


def is_long_hop(a, b, ratio=1.5):
    """True when the camera jumps further than 1.5 view-widths (e.g. from one front to another)."""
    dist = math.hypot((a[0] + a[2] - b[0] - b[2]) / 2.0, (a[1] + a[3] - b[1] - b[3]) / 2.0)
    return dist > ratio * max(a[2] - a[0], b[2] - b[0])


def hop_progress(move):
    t = min(1.0, move / 0.5)
    return t * t * (3.0 - 2.0 * t)


def hop_troop_fade(a, b, move):
    """Armies fade out while the camera is high on a long hop (a crowded pile of both fronts otherwise)."""
    if not is_long_hop(a, b):
        return 1.0
    t = hop_progress(move)
    return min(1.0, max(0.0, (abs(2.0 * t - 1.0) - 0.5) / 0.4))


def camera_path(a, b, move, limits=None):
    """Camera box at `move` (eased 0..1). Short moves glide straight. Long hops fly like a map app: the camera
    pulls out until both places fit, crosses, and settles in by the middle of the move, so the viewer never
    watches a blurry close-up slide across empty country."""
    if not is_long_hop(a, b):
        return [x + (y - x) * move for x, y in zip(a, b)]
    t = hop_progress(move)
    ax, ay, aw, ah = (a[0] + a[2]) / 2.0, (a[1] + a[3]) / 2.0, a[2] - a[0], a[3] - a[1]
    bx, by, bw, bh = (b[0] + b[2]) / 2.0, (b[1] + b[3]) / 2.0, b[2] - b[0], b[3] - b[1]
    dist = math.hypot(bx - ax, by - ay)
    w_line = math.exp(math.log(aw) + (math.log(bw) - math.log(aw)) * t)
    w_mid = max(aw, bw, dist * 1.25)
    if limits:                                         # never wider than the film's widest view (imagery edge)
        w_mid = min(w_mid, max(aw, bw, limits[2] - limits[0]))
    w = w_line + (w_mid - math.sqrt(aw * bw)) * 4.0 * t * (1.0 - t)
    h = w * ((ah / aw) + ((bh / bw) - (ah / aw)) * t)
    # the centre moves with the zoom: slow while pulling out, fast at the top, slow while settling
    u = 0.5 - 0.5 * math.cos(math.pi * t)
    cx, cy = ax + (bx - ax) * u, ay + (by - ay) * u
    if limits:                                         # slide the box back inside the film's widest view
        for lo, hi, size, k in ((limits[0], limits[2], w, 0), (limits[1], limits[3], h, 1)):
            c = cx if k == 0 else cy
            if size >= hi - lo:
                c = (lo + hi) / 2.0
            else:
                c = min(max(c, lo + size / 2.0), hi - size / 2.0)
            if k == 0:
                cx = c
            else:
                cy = c
    return [cx - w / 2.0, cy - h / 2.0, cx + w / 2.0, cy + h / 2.0]


def state_at(story, i, prev, move, clock, since=None, lead=LEAD_IN):
    """Map state during beat i. `prev` is where the beat starts from; `move` (eased 0..1) drives troops,
    camera and arrows; `clock` (0..1) drives the running date/time and loss counters; `since` is seconds into
    the beat and `lead` the lead-in length after which this beat's card, captions and markers appear."""
    beats = story["beats"]
    cur = beats[i]
    s = copy.deepcopy(cur)
    lerp = lambda a, b, t: a + (b - a) * t

    if "_cam_limits" not in story:
        boxes = [b["camera_bbox"] for b in beats] + [c["bbox"] for b in beats for c in b.get("camera_cues", [])]
        story["_cam_limits"] = [min(b[0] for b in boxes), min(b[1] for b in boxes),
                                max(b[2] for b in boxes), max(b[3] for b in boxes)]
    s["camera_bbox"] = camera_path(prev["camera_bbox"], cur["camera_bbox"], move, story["_cam_limits"])
    # 3D tilt (beat key "tilt", 0..1, engine/renderer.tilt_image): leans in and out with the move
    s["_tilt"] = lerp(float(prev.get("tilt", 0.0) or 0.0), float(cur.get("tilt", 0.0) or 0.0), move)
    # colour grade (warm morning, darkening under smoke) eases from the previous scene's with the camera
    g0, g1 = prev.get("grade") or {}, cur.get("grade") or {}
    s["_grade"] = {k: lerp(float(g0.get(k, 0.0)), float(g1.get(k, 0.0)), move) for k in ("warm", "dark", "cool")}
    # "Locate" (beat key "locate": {"country": name or list, "wide": bbox}; owner request, 1 Dec 2026): the camera
    # pulls out to a wide view of the country, its border draws itself on with the glow, then the camera zooms in
    # on the place, where the stamp and captions pop in once it has landed.
    loc = cur.get("locate")
    locate_t, zoomed, zoom_k = None, 1.0, 1.0
    if loc and prev is not cur:
        wide = loc.get("wide") or cur["camera_bbox"]
        sm = lambda v: v * v * (3.0 - 2.0 * v)
        A, B, C = 0.30, 0.55, 0.88
        if move < A:
            s["camera_bbox"] = camera_path(prev["camera_bbox"], wide, sm(move / A), story["_cam_limits"])
        elif move < B:
            s["camera_bbox"] = list(wide)
        else:
            s["camera_bbox"] = camera_path(wide, cur["camera_bbox"], sm(min(1.0, (move - B) / (C - B))),
                                           story["_cam_limits"])
        locate_t = (move - (A - 0.02)) / (B - A + 0.02)          # 0..1 across the border phase
        zoomed = max(0.0, min(1.0, (move - C) / 0.08))
        zoom_k = max(0.0, min(1.0, (move - B) / (C - B)))         # the tint fades as the camera closes in

    # Word-timed camera (beat key "camera_cues": [{at, bbox, sec}], resolved to seconds by engine/explainer.py):
    # after the beat's own move, the camera eases to each view on its spoken word ("airfields" -> the island,
    # "Sailors" -> back to the row); the next beat starts from the last one (build_full_video.previous_state)
    for cc in cur.get("camera_cues", []):
        if cc.get("_at") is None:
            continue
        sm = lambda v: v * v * (3.0 - 2.0 * v)
        u = 1.0 if since is None or since >= 1e8 else sm(max(0.0, min(1.0, (since - cc["_at"]) / float(cc.get("sec", 1.8)))))
        if u > 0.0:
            s["camera_bbox"] = camera_path(s["camera_bbox"], cc["bbox"], u, story["_cam_limits"])

    prev_fac = {f["name"]: f for f in prev.get("factions", [])}
    for fac in s.get("factions", []):
        p = prev_fac.get(fac["name"], {})
        fac["lost_numeric"] = int(round(lerp(p.get("lost_numeric", 0) or 0, fac.get("lost_numeric", 0) or 0, clock)))
        fac["active_str"] = _active_str(fac)
        # A documented total is shown exactly once the clock reaches it; values in between are rounded estimates
        fac["_exact"] = bool(fac.get("_documented")) and clock >= 0.999

    prev_corps = {c["id"]: c for c in prev.get("corps", [])}
    since_s = 1e9 if since is None else since
    # Whole-army fade for the aftermath (beat key "troop_opacity"), eased from the previous beat's level
    troops = lerp(float(prev.get("troop_opacity", 1.0)), float(cur.get("troop_opacity", 1.0)), move)
    troops *= hop_troop_fade(prev["camera_bbox"], cur["camera_bbox"], move)
    cur_ids = set()
    for c in s.get("corps", []):
        cur_ids.add(c["id"])
        p = prev_corps.get(c["id"])
        if p is None:
            # New on the map: appears at its own position and fades in (the opening fades in over 1.5 s)
            c["opacity"] = (min(1.0, since_s / 1.5) if i == 0 else move) if prev is not cur else 1.0
        else:
            c["coordinates"] = [lerp(a, b, move) for a, b in zip(p["coordinates"], c["coordinates"])]
            for k in FIGURE_KEYS:
                c[k] = int(round(lerp(p.get(k, 0), c.get(k, 0), move)))
        # Formation changes: infantry squares form and dissolve; a routed corps scatters and fades
        sq_from = 1.0 if p is not None and p.get("formation") == "squares" else 0.0
        sq_to = 1.0 if c.get("formation") == "squares" else 0.0
        c["squares"] = lerp(sq_from, sq_to, min(1.0, move / 0.4))
        rout_from = 1.0 if p is not None and p.get("rout") else 0.0
        c["rout_amount"] = 1.0 if (c.get("rout") and rout_from) else (move if c.get("rout") else 0.0)
        c["opacity"] = c.get("opacity", 1.0) * (1.0 - 0.75 * c["rout_amount"]) * troops
    if move < 1.0:
        for cid, p in prev_corps.items():
            if cid not in cur_ids:
                gone = copy.deepcopy(p)
                gone["rout_amount"] = 1.0 if p.get("rout") else 0.0
                gone["opacity"] = (1.0 - move) * (0.25 if p.get("rout") else 1.0) * float(prev.get("troop_opacity", 1.0))                     * hop_troop_fade(prev["camera_bbox"], cur["camera_bbox"], move)
                s["corps"].append(gone)

    # Seconds into the beat and the length of its motion, so flying symbols launch once the camera has arrived
    # and keep coming in waves until the beat ends (engine/war_icons.py)
    move_dur = None
    if since is not None and 0.0 < move < 1.0 and since > 0.05:
        lo, hi = 0.0, 1.0
        for _ in range(30):                                  # invert the smoothstep easing: t with 3t^2 - 2t^3 = move
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if mid * mid * (3 - 2 * mid) < move else (lo, mid)
        move_dur = since / max(1e-3, (lo + hi) / 2)
    for v in s.get("vectors", []):
        v["progress"] = move
        v["since"] = 1e9 if since is None else since
        if move_dur:
            v["move_dur"] = move_dur

    if not story.get("_timeline"):
        return s

    # In timeline mode the formations show only men still standing; the fallen lie on the ground, and their
    # number always matches the loss counters
    _sync_fallen(story, s, i, clock)

    # Running clock
    p_dt = prev.get("_dt", cur["_dt"])
    # beat key "clock_cut" (Pearl Harbor, Dec 2026): a film told out of date order (background years, a flash-
    # forward to the salvage) jumps straight to this beat's date instead of running the clock backwards or
    # sweeping through years
    if cur.get("clock_cut"):
        p_dt = cur["_dt"]
    dt = p_dt + (cur["_dt"] - p_dt) * clock
    # an untimed beat at either end of the move keeps the hour off the clock while it runs, so no hour is implied
    hidden = cur.get("_hide_time") or prev.get("_hide_time")
    show_time = (cur["_has_time"] and (clock >= 0.999 or not hidden)) or (clock < 0.999 and not hidden)
    s["clock_main_label"], s["clock_sub_label"] = clock_labels(story, dt, show_time)
    # beat keys "clock_main" / "clock_note": the clock card's lines for a span rather than a moment ("1937 – 1941",
    # "Flash-forward"); they apply once the move has begun, so the previous beat's own lines leave with it
    if cur.get("clock_main") and (clock > 0.02 or cur.get("clock_cut")):
        s["clock_main_label"] = cur["clock_main"]
    elif prev.get("clock_main"):       # before the move: the previous beat's own line, never the bare date behind it
        s["clock_main_label"] = prev["clock_main"]     # (Siege of Tyre, Dec 2026: "1 January 1900" flashed at each join)
    # a previous scene that moved its date on with hero_steps ended on its last step, not on its own date: show that
    # until the move begins (Troy rough cut, Dec 2026: "1858" and "MAY 1872" flashed for 0.1 s at two joins)
    prev_steps = [h for h in prev.get("hero_steps", []) if h.get("main")] if prev is not cur else []
    if prev_steps and clock <= 0.02 and not cur.get("clock_cut"):
        s["clock_main_label"] = prev_steps[-1]["main"]
    if cur.get("clock_note") and (clock > 0.02 or cur.get("clock_cut")):
        s["clock_sub_label"] = cur["clock_note"]
    elif prev.get("clock_note"):
        s["clock_sub_label"] = prev["clock_note"]
    s["_when"] = dt                    # the moment on the clock (territory mode draws the ground held then)
    s["_clock_fraction"] = (dt - story["_t0"]).total_seconds() / max(1.0, (beats[-1]["_dt"] - story["_t0"]).total_seconds())

    # Text follows the lead-in: the old card and captions fade out at once; the new card, captions and battle
    # markers fade in only when the clock has arrived at this beat's time (`since` seconds into the beat),
    # so the words on screen always match the clock.
    since = 1e9 if since is None else since
    arrive = max(0.0, min(1.0, (since - lead + 0.4) / 0.4))
    leave = max(0.0, 1.0 - since / 0.35) if prev is not cur else 0.0

    # a marker shows its time only when the beat has a documented time; date-only beats show the date
    # (never an invented "12:00 a.m." in a film where some other beats carry times)
    label_of = lambda b: (_fmt_time(b["_dt"]) if story["_hourly"] and b.get("_has_time", True)
                          else f"{b['_dt'].day} {MONTHS[b['_dt'].month - 1][:3]}")
    # Markers from earlier beats shrink to a small, faint X with no text, so later action stays readable
    s["markers"] = [dict(m, alpha=0.4, label=None, small=True) for b in beats[:i] for m in b.get("markers", [])]
    # A battle marker lands once the troops have mostly arrived, not while the attack is still on its way
    landed = min(arrive, max(0.0, min(1.0, (move - 0.6) / 0.2)))
    s["markers"] += [dict(m, alpha=landed, label=m.get("label", label_of(cur))) for m in cur.get("markers", [])]
    s["callouts"] = [dict(c, alpha=min(arrive, zoomed)) for c in cur.get("callouts", [])]
    # Route trails: every earlier "route" move stays as a faint trail; this beat's draws itself with its arrow
    s["routes"] = [dict(v, progress=1.0, alpha=0.8) for b in beats[:i] for v in b.get("vectors", []) if v.get("route")]
    s["routes"] += [dict(v, progress=move, alpha=1.0, live=move < 0.999) for v in cur.get("vectors", []) if v.get("route")]
    # Location stamp lands with the clock, like the captions
    s["stamp_alpha"] = min(arrive, zoomed) if cur.get("stamp") else 0.0
    # Computed dead ground and the ridge-profile panel fade in with the clock and out at the next beat
    s["dead_alpha"] = arrive if cur.get("dead_ground") else (leave if prev.get("dead_ground") else 0.0)
    s["profile_alpha"] = arrive if cur.get("profile") else 0.0
    if leave > 0:
        s["callouts"] += [dict(c, alpha=leave) for c in prev.get("callouts", [])]

    # Country / area highlight (engine/highlight.py): the border draws on as the clock arrives, then glows and
    # fills; `t` is seconds since it started. It fades out over the next beat's first second, or with
    # "persist": true stays faintly (finished, no flag) for the rest of the film.
    as_list = lambda h: [] if not h else (h if isinstance(h, list) else [h])
    loc_hl = lambda b: ([{"country": c} for c in as_list((b.get("locate") or {}).get("country"))]
                        if b.get("locate") else [])
    started = since - (lead - 0.4)
    s["highlights"] = [dict(h, t=1e9, alpha=0.35) for b in beats[:max(0, i - 1)] for h in as_list(b.get("highlight"))
                       if h.get("persist")]
    if prev is not cur:
        prev_fade = max(0.0, 1.0 - since / 1.0)
        s["highlights"] += [dict(h, t=1e9, alpha=max(0.35 if h.get("persist") else 0.0, prev_fade))
                            for h in as_list(prev.get("highlight")) + loc_hl(prev) if h.get("end") is None]
    # "end" (seconds, like "start"): the highlight fades out over a second from then, inside its own beat (Tyre:
    # Lebanon's border goes before the camera lands on the town, where the coarse border would cross the sea)
    hl_out = lambda h: 1.0 if h.get("end") is None else max(0.0, 1.0 - (started - float(h["end"])) / 1.0)
    s["highlights"] += [dict(h, t=started - float(h.get("start", 0.0)), alpha=min(1.0, hl_out(h)))
                        for h in as_list(cur.get("highlight")) if started - float(h.get("start", 0.0)) > 0
                        and hl_out(h) > 0.0]
    if loc:   # the locate border draws during the wide shot (2.6 s draw + 1 s fill across the border phase)
        t_hl = 1e9 if locate_t is None else locate_t * 3.6
        a_hl = 1.0 if locate_t is None else 1.0 - 0.8 * zoom_k
        s["highlights"] += [dict(h, t=t_hl, alpha=a_hl) for h in loc_hl(cur) if t_hl > 0]

    # Placed war symbols (engine/war_icons.py) appear with the clock and drift along their heading as the beat
    # plays; a "hit" burst shows once the beat's markers have landed. The previous beat's fade out with its captions.
    # placed symbols appear once the camera is closing in (they are drawn at a fixed size: on a wide view in
    # mid-flight they would pile up), and a hit lands at 55% of the beat's motion, with the place in frame
    same_view = max(abs(a - b) for a, b in zip(prev["camera_bbox"], cur["camera_bbox"])) < \
        0.1 * (cur["camera_bbox"][2] - cur["camera_bbox"][0])
    near = 1.0 if (prev is cur or same_view) else max(0.0, min(1.0, (move - 0.45) / 0.2))
    s["drops"] = [dict(d, since=since, alpha=1.0) for d in cur.get("drops", [])]
    if leave > 0:
        s["drops"] += [dict(d, since=1e9, alpha=leave) for d in prev.get("drops", [])]
    s["icons"] = [dict(ic, move=move, since=since, alpha=min(arrive, near),
                       **({"move_dur": move_dur} if move_dur else {})) for ic in cur.get("icons", [])]
    if leave > 0:
        s["icons"] += [dict(ic, move=1.0, since=1e9, alpha=leave, hit=False) for ic in prev.get("icons", [])]

    # Ancient formations (engine/squads.py): timed in seconds from the scene's start, like the icons
    s["squads"] = [dict(q, since=since, alpha=min(arrive, near)) for q in cur.get("squads", [])]
    if leave > 0:
        s["squads"] += [dict(q, since=1e9, alpha=leave) for q in prev.get("squads", [])]

    # Glowing line traces (engine/trace.py): draw on as the clock arrives, name pops in; fade at the next beat
    s["traces"] = [dict(tr, t=1e9, alpha=0.35) for b in beats[:max(0, i - 1)] for tr in as_list(b.get("trace"))
                   if tr.get("persist")]
    if prev is not cur:
        prev_fade = max(0.0, 1.0 - since / 1.0)
        s["traces"] += [dict(tr, t=1e9, alpha=max(0.35 if tr.get("persist") else 0.0, prev_fade))
                        for tr in as_list(prev.get("trace"))]
    s["traces"] += [dict(tr, t=started - float(tr.get("start", 0.0)), alpha=1.0)
                    for tr in as_list(cur.get("trace")) if started - float(tr.get("start", 0.0)) > 0]
    # Living motion (engine/motion_fx.py), timed from the clock's arrival like the highlights; fires marked
    # "persist" keep burning through later beats, others fade with the previous beat's captions
    el_t = lambda el: 1e9 if since >= 1e8 else started - float(el.get("start", 0.0))
    for key in ("flights", "flak", "guns"):
        s[key] = [dict(x, t=el_t(x), alpha=1.0) for x in cur.get(key, [])]
    burning = 1e9 if since >= 1e8 else 60.0 + since
    s["fires"] = [dict(f, t=burning, alpha=0.9) for b in beats[:max(0, i - 1)] for f in b.get("fires", [])
                  if f.get("persist")]
    if prev is not cur:
        s["fires"] += [dict(f, t=burning, alpha=0.9 if f.get("persist") else leave) for f in prev.get("fires", [])]
    if cur.get("fires_out"):                       # the fires are out (a flash-forward, days later): none inherited
        s["fires"] = []
    # a fire with `end_cue` dies down over 3 s from its word (Tyre: "Alexander does not give up")
    out = lambda f: 1.0 if f.get("_end") is None else (0.0 if since >= 1e8 else
                                                       1.0 - min(1.0, max(0.0, (since - f["_end"]) / 3.0)))
    s["fires"] += [dict(f, t=el_t(f), alpha=out(f)) for f in cur.get("fires", [])]
    s["_frame_seed"] = 0.0 if since >= 1e8 else since
    s["_move"], s["_since"] = move, since          # photo cards push in with the move; chapter cards run on seconds

    if leave > 0 and prev.get("bottom_card"):
        s["bottom_card"], s["card_alpha"] = prev["bottom_card"], leave
    else:
        s["card_alpha"] = arrive
    # Explainer layer (engine/explainer.py; owner direction 11 Dec 2026): elements arrive on the spoken word
    if cur.get("cues") or prev.get("cues") or story["meta"].get("hud") == "clean" or \
            any("cue" in v for v in cur.get("vectors", [])):
        from engine import explainer
        explainer.apply_state(story, s, cur, prev, since, leave)
    return s


def opening_state(story, intro_zoom, scale_bbox):
    """The wide establishing shot the film opens on: beat 0's moment, no armies yet."""
    first = copy.deepcopy(story["beats"][0])
    first["corps"], first["vectors"], first["callouts"], first["markers"] = [], [], [], []
    first["routes"], first["stamp_alpha"] = [], 0.0
    first["dead_alpha"], first["profile_alpha"] = 0.0, 0.0
    first["highlights"], first["highlight"], first["locate"] = [], None, None
    first["icons"], first["traces"], first["trace"], first["drops"] = [], [], None, []
    first["flights"], first["flak"], first["guns"], first["fires"], first["tilt"] = [], [], [], [], 0.0
    first["cues"], first["_hero_t"], first["_opening"] = [], None, True
    first["camera_bbox"] = scale_bbox(first["camera_bbox"], intro_zoom)
    if story.get("_timeline"):
        first["_drops"] = []
    return first
