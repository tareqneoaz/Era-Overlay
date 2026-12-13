"""Effects library (workflow Gate 0; owner rule, 11 Dec 2026: "the sound effect should be realistic and loud enough
to hear properly"). Realistic effects generated once with ElevenLabs sound effects, level-matched, and listed in
assets/sfx/catalog.json with their prompt, source and use. Every film takes its effects from here instead of the
synthesised set in engine/sfx_synth.py.

    python engine/sfx_library.py generate      # generates the missing effects (needs the ElevenLabs key)
    python engine/sfx_library.py demo          # writes assets/sfx/demo.mp4: each effect with its name on screen

The key: on the PC, the ELEVENLABS_API_KEY environment variable; in a cloud session the network proxy adds it.
"""
import json
import os
import subprocess
import sys
import time
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIB = os.path.join(ROOT, "assets", "sfx")
API = "https://api.elevenlabs.io/v1/sound-generation?output_format=mp3_44100_128"
REAL = "realistic field recording, no music, no voices"

# id, kind, seconds, prompt, what it is for
CATALOG = [
    # aircraft
    ("prop_fighter_flyby", "aircraft", 5, "A single World War II propeller fighter plane flies low overhead from left to right, loud radial engine roar", "one aircraft crossing the map (WWII)"),
    ("bomber_formation", "aircraft", 8, "Many World War II four-engine propeller bombers fly overhead together, loud pulsing propeller drone with clear engine growl and beating rhythm, approaching then passing", "waves of aircraft approaching (WWII)"),
    ("dive_bomber", "aircraft", 5, "A World War II dive bomber screaming down in a steep dive, rising engine whine, then pulling out", "dive attacks on ships or targets"),
    ("jet_flyby", "aircraft", 5, "A modern fighter jet passes low and fast overhead, powerful turbine roar and rumble", "modern air strikes"),
    ("drone_buzz", "aircraft", 6, "A small military attack drone with a buzzing two-stroke propeller engine passes overhead", "drone attacks"),
    # bombs, explosions, impacts
    ("bomb_impact", "explosion", 4, "A heavy aerial bomb explodes nearby, sharp blast, deep boom and falling debris", "a bomb or shell landing"),
    ("ship_magazine_explosion", "explosion", 7, "An enormous explosion of a warship's ammunition magazine, massive deep blast rolling across water, long rumbling tail", "a ship blowing up (e.g. USS Arizona)"),
    ("explosion_distant", "explosion", 6, "Three large explosions about a mile away, each a sharp crack followed by a rolling boom and echo, debris settling", "a battle seen from far away"),
    ("missile_launch", "explosion", 5, "A ballistic missile launches, ignition roar and rushing rocket exhaust climbing away", "missile launches"),
    ("missile_impact", "explosion", 4, "A cruise missile streaks in with a rushing whoosh and hits with a huge explosion", "missile strikes"),
    ("torpedo_hit", "explosion", 5, "A torpedo strikes a steel warship: a heavy explosion against the hull, a loud metallic crunch, then a tall column of water splashing down hard and steel groaning", "torpedo hits on ships"),
    # guns
    ("flak_aa_fire", "guns", 6, "Anti-aircraft guns firing rapidly at planes, staccato pom-pom bursts and flak shells popping in the sky", "air defence firing back"),
    ("machine_gun_distant", "guns", 5, "Machine guns firing bursts at a distance, crackling rattle echoing", "infantry fighting"),
    ("artillery_salvo", "guns", 6, "A battery of field artillery guns firing a salvo, heavy booms in sequence with echo", "artillery barrages (20th century)"),
    ("naval_gun_salvo", "guns", 6, "A battleship fires its main guns: three enormous separate cannon blasts a second apart, each a huge concussive boom with a long rolling echo over open sea", "warships firing"),
    ("musket_volley", "guns", 4, "A line of 19th century infantry fire one musket volley together: a single ragged crash of many muskets within one second, then echo and silence, then distant shouting", "musket battles (1700s-1860s)"),
    ("cannon_19th_century", "guns", 5, "Several 19th century muzzle-loading cannons fire one after another, deep booms across a field", "cannon in pre-1900 battles"),
    # ground and sea
    ("tank_column", "vehicles", 8, "A column of heavy tanks rolling past, diesel engines and squeaking clanking metal tracks", "armour advancing"),
    ("warship_underway", "sea", 8, "A large steam warship moving through the sea, engine hum, bow wave and water rushing along the hull", "ships moving"),
    ("harbour_morning", "sea", 8, "Close-up of small waves lapping against a wooden pier in a harbour, clear seagull calls overhead, a ship bell rings once in the distance", "quiet scenes before an attack"),
    ("ship_alarm", "sea", 5, "A warship's general quarters alarm, urgent repeating klaxon and bell on deck", "the moment a ship is attacked"),
    # atmosphere
    ("air_raid_siren", "atmosphere", 8, "A World War II air raid siren winding up and wailing over a city", "air raids, warnings"),
    ("fire_large", "atmosphere", 8, "A large fire burning fiercely, roaring flames, crackling and popping", "burning ships, cities, oil"),
    ("wind_open", "atmosphere", 8, "Strong wind blowing across open empty land, gusts", "deserts, plains, mountains"),
    ("morse_radio", "atmosphere", 6, "Old military radio, morse code beeps through static and crackle", "warnings, intercepted messages"),
    ("crowd_cheer_distant", "atmosphere", 6, "A large crowd in a city square cheering and shouting in the distance", "celebrations, declarations"),
    # ancient sieges and the sea (Siege of Tyre, added 13 Dec 2026 for its Gate 0 demo; owner approval pending)
    ("sea_surf_shore", "ancient", 8, "Mediterranean waves breaking gently on a rocky shore and a sandy beach, steady unhurried surf rhythm, light breeze", "a coast, an island, calm sea under the map"),
    ("gulls_coast", "ancient", 8, "Seagulls calling over a calm sea coast, light breeze, small waves in the distance", "harbours and coasts, quiet openings"),
    ("stone_work", "ancient", 8, "Ancient builders at work by the sea: heavy stones dropped and dragged, stone blocks knocking together, wooden mallets driving stakes, rubble tipped into shallow water with splashes", "building a causeway, a wall or a dam"),
    ("tower_creak", "ancient", 7, "A tall wooden siege tower creaking and groaning in the wind, ropes straining, heavy timber joints cracking under load", "siege towers, wooden works under strain"),
    ("oars_rowing", "ancient", 8, "An ancient wooden warship rowed fast by many oarsmen: oar blades splashing into the water together in a steady rhythm, wooden oars knocking in their ports, water rushing past the hull", "galleys under oar (triremes, quinqueremes)"),
    ("splash_heavy", "ancient", 3, "A large heavy stone block dropped into the sea from a height, one deep splash, then water settling", "stones going into the water, a ship's ram, a sinking"),
    ("chain_rattle", "ancient", 4, "A heavy iron anchor chain rattling and dragging over the side of a wooden ship, clanking links", "anchors, chains, cranes"),
    ("arrow_volley", "ancient", 4, "A volley of many arrows released by archers: bowstrings twanging together, arrows whooshing through the air and thudding into wood", "archers shooting from walls or ships"),
    ("battle_shouts_distant", "ancient", 6, "Hundreds of soldiers shouting a battle cry together far away across water, no words can be made out, echo off stone walls", "an assault, a charge, a sally", "realistic field recording, no music"),
    ("battering_ram", "ancient", 6, "A heavy wooden battering ram striking a thick stone city wall again and again, deep booming thuds, stone cracking, timber groaning", "rams and engines against a wall"),
    ("wall_collapse", "ancient", 6, "A long section of an ancient stone city wall collapsing: cracking, a rumbling roar of falling masonry, then dust and rubble settling", "a breach, a wall coming down"),
    ("catapult_release", "ancient", 4, "An ancient torsion catapult released: rope creak, the wooden arm snaps forward with a loud thwack, a stone whistles away", "stone-throwers and bolt-throwers"),
    ("melee_ancient", "ancient", 6, "Close fighting in an ancient battle: swords and spears clashing on bronze shields, men shouting, footsteps on stone rubble", "hand-to-hand fighting on walls and breaches", "realistic field recording, no music"),
]
PENDING = set()   # the 13 "ancient" effects were approved with the Tyre Gate 0 demo, 13 Dec 2026 (#56)
_APPROVED_13_DEC = {"sea_surf_shore", "gulls_coast", "stone_work", "tower_creak", "oars_rowing", "splash_heavy", "chain_rattle",
           "arrow_volley", "battle_shouts_distant", "battering_ram", "wall_collapse", "catapult_release", "melee_ancient"}


def _generate(eid, seconds, prompt, out_mp3, real=REAL):
    body = json.dumps({"text": f"{prompt}, {real}", "duration_seconds": seconds, "prompt_influence": 0.5}).encode()
    headers = {"Content-Type": "application/json"}
    key = os.environ.get("ELEVENLABS_API_KEY", "")
    if key:
        headers["xi-api-key"] = key
    for attempt in range(3):
        try:
            req = urllib.request.Request(API, data=body, headers=headers, method="POST")
            with urllib.request.urlopen(req, timeout=120) as r:
                data = r.read()
            if len(data) < 4000:
                raise RuntimeError("empty audio")
            with open(out_mp3, "wb") as f:
                f.write(data)
            return
        except Exception as e:                       # noqa: BLE001
            if attempt == 2:
                raise
            print(f"[SFX] {eid}: {e}; retrying")
            time.sleep(5 * (attempt + 1))


def _level(src, dst):
    """Even loudness across the library (about -16 LUFS, peaks under -1 dB), so a gain means the same for every effect."""
    meas = subprocess.run(["ffmpeg", "-hide_banner", "-i", src, "-af", "ebur128", "-f", "null", "-"],
                          capture_output=True, text=True).stderr
    i_lufs = float([ln for ln in meas.splitlines() if ln.strip().startswith("I:")][-1].split()[1])
    gain = max(-20.0, min(20.0, -16.0 - i_lufs))      # measured gain, not one-pass loudnorm (uneven on short clips)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", src, "-af",
                    f"volume={gain:.2f}dB,alimiter=limit=0.84:level=false", "-ar", "44100", "-ac", "2",
                    "-b:a", "192k", dst], check=True)


def generate(force=False):
    """force: makes every effect again (same prompts), e.g. after the ElevenLabs plan is upgraded."""
    os.makedirs(os.path.join(LIB, "raw"), exist_ok=True)
    entries = []
    cat = os.path.join(LIB, "catalog.json")
    old = json.load(open(cat, encoding="utf-8")) if os.path.exists(cat) else {}
    old_by_id = {e["id"]: e for e in old.get("effects", [])}
    for eid, kind, sec, prompt, use, *suffix in CATALOG:
        real = suffix[0] if suffix else REAL
        raw = os.path.join(LIB, "raw", f"{eid}.mp3")
        out = os.path.join(LIB, f"{eid}.mp3")
        if force:
            for f in (raw, out):
                if os.path.exists(f):
                    os.remove(f)
        if not os.path.exists(raw):
            print(f"[SFX] generating {eid} ({sec} s)")
            _generate(eid, sec, prompt, raw, real)
        if not os.path.exists(out):
            _level(raw, out)
        old_e = old_by_id.get(eid)
        if old_e and not force:                       # keep what is recorded for effects already made
            entries.append(old_e)
            continue
        entries.append({"id": eid, "kind": kind, "seconds": sec, "file": f"assets/sfx/{eid}.mp3", "use": use,
                        "prompt": f"{prompt}, {real}",
                        "source": f"ElevenLabs sound effects (generated for Era Overlay, {time.strftime('%d %b %Y')}, "
                                  "paid plan: commercial use)",
                        **({"status": "awaiting owner approval (Gate 0 demo)"} if eid in PENDING else {})})
    licence = old.get("licence", "")
    if force:
        licence = (f"Regenerated {time.strftime('%d %b %Y')}; set the ElevenLabs plan here (paid plans include "
                   "commercial use).")
    with open(cat, "w", encoding="utf-8") as f:     # keeps the owner's approval and the licence note
        json.dump({"approved_by_owner": old.get("approved_by_owner"), "licence": licence, "effects": entries}, f,
                  indent=1)
    print(f"[SFX] {len(entries)} effects in {LIB}")


# old cue names in existing stories -> the library effect that replaces the synthesised one
ALIASES = {"cannon_salvo": "cannon_19th_century", "distant_artillery": "artillery_salvo"}


def install(sfx_dir):
    """Copies the library into a project's audio/sfx as WAV (44.1 kHz stereo, levels kept: no peak normalising),
    after the synthesised effects, so a story cue takes the real recording when the library has one. Any catalogue id
    can be a beat sfx_cue."""
    if not os.path.isdir(LIB):
        return 0
    n = 0
    targets = [(e[0], e[0]) for e in CATALOG] + list(ALIASES.items())
    for name, eid in targets:
        src = os.path.join(LIB, f"{eid}.mp3")
        if os.path.exists(src):
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", src, "-ar", "44100", "-ac", "2",
                            "-c:a", "pcm_s16le", os.path.join(sfx_dir, f"{name}.wav")], check=True)
            n += 1
    print(f"[SFX] {n} realistic library effects installed from assets/sfx")
    return n


def demo(out=None):
    """A demo video: each effect plays over a dark card naming it and what it is for."""
    from PIL import Image, ImageDraw, ImageFont
    out = out or os.path.join(LIB, "demo.mp4")
    tmp = os.path.join(LIB, "_demo")
    os.makedirs(tmp, exist_ok=True)

    def font(size, bold=True):
        for p in ("C:/Windows/Fonts/segoeuib.ttf" if bold else "C:/Windows/Fonts/segoeui.ttf",
                  "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else
                  "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"):
            if os.path.exists(p):
                return ImageFont.truetype(p, size)
        return ImageFont.load_default()

    parts = []
    for k, (eid, kind, sec, prompt, use, *_) in enumerate(CATALOG, 1):
        img = Image.new("RGB", (1280, 720), (24, 30, 40))
        d = ImageDraw.Draw(img)
        d.text((80, 200), f"{k} / {len(CATALOG)}   {kind.upper()}", font=font(30), fill=(212, 168, 79))
        d.text((80, 260), eid.replace("_", " "), font=font(64), fill=(245, 243, 238))
        d.text((80, 360), f"For: {use}", font=font(34, False), fill=(200, 196, 188))
        card = os.path.join(tmp, f"{k:02d}.png")
        img.save(card)
        clip = os.path.join(tmp, f"{k:02d}.mp4")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-i", card,
                        "-i", os.path.join(LIB, f"{eid}.mp3"), "-af", "apad=pad_dur=0.8", "-shortest",
                        "-c:v", "libx264", "-tune", "stillimage", "-pix_fmt", "yuv420p", "-r", "24",
                        "-c:a", "aac", "-b:a", "192k", "-ar", "44100", clip], check=True)
        parts.append(clip)
    lst = os.path.join(tmp, "list.txt")
    with open(lst, "w") as f:
        f.writelines(f"file '{os.path.abspath(p)}'\n" for p in parts)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", out],
                   check=True)
    print(f"[SFX] demo: {out}")


def under_voice(project, out=None, fx_gain=0.55):
    """How the effects sit in a film: three of the owner's lines (read only, never changed) with effects placed under
    them through the film's own voice chain, ducking and fx_gain, mastered to -14 LUFS like a film."""
    import numpy as np
    from engine.sfx_synth import SR, CUE_GAIN, _place, _decode, _duck_envelope, save_wav
    from engine.sound_design import _process_voice
    proj = os.path.join(ROOT, "projects", project)
    out = out or os.path.join(LIB, "demo_under_voice.wav")
    # (owner line, [(effect, seconds after the line starts, gain)])
    plan = [("18", [("bomber_formation", 0.0, 1.0), ("prop_fighter_flyby", 3.5, 1.0)]),
            ("19", [("dive_bomber", 1.0, 1.0), ("bomb_impact", 4.2, 1.0), ("flak_aa_fire", 6.5, 0.9),
                    ("torpedo_hit", 10.5, 1.0)]),
            ("21", [("ship_magazine_explosion", 2.2, 1.1), ("fire_large", 6.0, CUE_GAIN.get("fire_large", 0.7)),
                    ("ship_alarm", 9.0, 0.6)])]
    clips, t, starts = [], 0.8, []
    for line, _ in plan:
        c = _decode(os.path.join(proj, "audio", "import", f"{line}.wav"))
        clips.append(c)
        starts.append(t)
        t += len(c) / SR + 1.6
    total = int((t + 2.0) * SR)
    voice = np.zeros(total)
    for c, s0 in zip(clips, starts):
        voice[int(s0 * SR):int(s0 * SR) + len(c)] += c
    voice = _process_voice(voice / np.max(np.abs(voice)) * 0.89, os.path.join(LIB, "_demo"))
    fx = np.zeros((total, 2))
    for (line, cues), s0 in zip(plan, starts):
        for eid, at, g in cues:
            raw = subprocess.run(["ffmpeg", "-v", "error", "-i", os.path.join(LIB, f"{eid}.mp3"), "-f", "f32le",
                                  "-ac", "2", "-ar", str(SR), "-"], capture_output=True, check=True).stdout
            c = np.frombuffer(raw, dtype=np.float32).astype(np.float64).reshape(-1, 2)     # stereo kept
            _place(fx, c, s0 + at, g)
    mix = np.stack([voice, voice], axis=1) + fx * fx_gain * _duck_envelope(voice, 0.3)[:, None]
    mix /= max(1.0, np.max(np.abs(mix)) / 0.97)
    tmp = out + ".tmp.wav"
    save_wav(tmp, mix)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", tmp, "-af", "loudnorm=I=-14:TP=-1.0:LRA=11", "-ar",
                    "44100", out], check=True)
    os.remove(tmp)
    print(f"[SFX] effects under the owner's voice (fx_gain {fx_gain}): {out}")


if __name__ == "__main__":
    {"generate": lambda: generate("--force" in sys.argv), "demo": demo, "under_voice": lambda: under_voice(*sys.argv[2:])}[sys.argv[1] if len(sys.argv) > 1 else "generate"]()
