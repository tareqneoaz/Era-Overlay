"""TTS-optimised voice script for Thermopylae (Google AI Studio, gemini-3.8-flash-tts, voice Charon).

The house method (brand/ANIMATION_STYLE.md section 8, D-Day): each passage opens with a square-bracket tone tag
that the model acts but does not speak; the model's own tags pace it: <short pause>, <long pause>, <breath>.
Punctuation does the rest (full stops for beats, commas for small breaths, "..." for a held thought, a dash for an
aside). The spoken words are exactly the script's words (research/write_script.py): this file checks that, so the
voice text can never drift from the approved script.

Writes:
- research/voice/style.txt         the Style box
- research/voice/full_script.txt   the whole film's Text box (recorded in one paste once the script is approved)
- research/voice/test_script.txt   segments 1-2, the two-minute test
- research/RECORDING_TEST.md       the test's recording sheet
Run: python3 research/voice_script.py
"""
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from write_script import SEGMENTS  # noqa: E402

STYLE = (
    "A grounded documentary narrator with a warm, low, intimate voice, speaking to one curious listener who is "
    "looking at a map of Thermopylae, where the sea of 480 BC has turned into fields. A slow, human pace, about 130 "
    "words per minute, never rushed: breathe between thoughts and honour every pause tag with a real silence. "
    "Follow the tone in square brackets at the start of each passage; never read the bracketed words aloud. Vary "
    "the energy as a person telling a story would: quiet and close at the start, curious while investigating, "
    "faster and harder in the fighting, slow and grave at the deaths, a lift of wonder at the answer, warm at the "
    "end. Quotes and inscriptions are read plainly, never acted. Numbers are said carefully. No theatrical "
    "flourishes, never triumphant. Pronounce Thermopylae as \"ther-MOP-ih-lee\", Herodotus as \"heh-ROD-uh-tus\", "
    "Xerxes as \"ZURK-seez\", Leonidas as \"lee-ON-ih-dus\", Kolonos as \"KOL-oh-nos\", Sperchios as "
    "\"SPER-kee-os\", Pausanias as \"paw-SAY-nee-us\", travertine as \"TRAV-er-teen\"."
)

# One string per script segment, in order. Tags: [tone] <short pause> <long pause> <breath>.
VOICE = [
    # 1 The sea was here (hook)
    "[quiet, close, slightly ominous, slow] In four eighty BC... Persian soldiers were driven into the sea at "
    "Thermopylae. <short pause> Many drowned. <long pause> "
    "[matter-of-fact, gentle] That's what the ancient historian Herodotus tells us. <long pause> "
    "[softer, wondering, slow, as if looking out over the land] But look at Thermopylae today. <long pause> "
    "Fields. <short pause> Open land. <short pause> The nearest sea is more than four kilometres away. <long pause> "
    "[a real question, curious, unhurried] So where was the sea... when this battle was fought? <long pause> "
    "[clear, confident, a little brisker] It didn't simply drain away. <short pause> Back then, the sea stood a "
    "little higher than it does now. <breath> The answer is buried under these fields, and geologists have drilled "
    "down to it.",
    # 2 Was Herodotus wrong?
    "[thoughtful, open, investigating] Maybe Herodotus got it wrong. <short pause> Scholars think he saw this place "
    "himself. <breath> He describes the road. A steep mountain on one side. <short pause> On the other... "
    "<short pause> marshes, and the sea. <long pause> "
    "[brisker, purposeful, a hint of intrigue] To find out where, geologists didn't look at the surface. "
    "<short pause> They drilled through it. <breath> Each core is a column of the ground itself, layer on layer, "
    "from the fields, down to the old sea floor. <long pause> "
    "[lifted, quietly excited, a discovery] The geologists found something extraordinary. <short pause> Beneath the "
    "modern plain, the old shoreline was still there. <breath> Around the time of the battle, the water reached "
    "almost to the foot of the mountains. <long pause> "
    "[slower, weighty, letting it land] Between the mountain and the sea was a narrow strip of land. <short pause> "
    "This was the battlefield Herodotus described. <long pause> "
    "[intimate, a small reveal] One core even shows what lay at the water's edge, around that era... "
    "<short pause> a marsh.",
    # 3 How narrow, and how sure?
    "[plain, curious] How narrow was that strip? <short pause> Where the Greeks would make their stand... about ten "
    "to twenty metres. <long pause> "
    "[simple, visual] No sea cliff. <short pause> Just a gentle slope, down to a marshy shore, where boats could come "
    "in. <long pause> "
    "[honest, calm, conversational, not defensive] A word on how sure this is. <short pause> The line on this map is "
    "a reconstruction. <breath> Out in the gulf, it could be off by a few hundred metres. <short pause> But at the "
    "pass, the cores were drilled straight across the old shore, from the foot of the mountain, out toward the sea. "
    "<long pause> "
    "[firm, conclusive, slower on the last line] So Herodotus wasn't wrong. <short pause> In four eighty BC, the sea "
    "was a stone's throw from the road. <long pause> And that is exactly why a battle was fought here.",
    # 4 Why the sea mattered in the battle
    "[steady, gathering momentum] In the late summer of four eighty BC, Xerxes, king of Persia, led a huge army south "
    "into Greece. <short pause> Here, the road squeezed between the mountain and the sea. <long pause> "
    "[measured, clear with the numbers] A few thousand Greeks, perhaps seven thousand, rebuilt an old wall across "
    "the strip... <short pause> and waited. <short pause> Three hundred of them were Spartans. <breath> The Persian "
    "army was far larger. <short pause> Exactly how much larger is still argued over. <long pause> "
    "[tighter, more urgent] The Persians had the larger army. <short pause> But the landscape worked against them. "
    "<short pause> They couldn't spread out. <breath> They had to attack through a narrow strip of land, "
    "<short pause> with the sea on one side, <short pause> and the mountain on the other. <long pause> "
    "[faster, harder, driving] For two days they attacked. Wave after wave. <short pause> For two days, the Greeks "
    "held. <long pause> "
    "[low, tense, a turn] The sea closed one side of the pass. <short pause> The mountain should have closed the "
    "other. <long pause> It didn't. <short pause> A local man showed Xerxes a path over the top. <breath> By dawn, "
    "Persian troops were on the mountain, <short pause> heading down behind the Greeks. <long pause> "
    "[quiet, plain] Most of the Greeks left. <short pause> The Spartans stayed, with the Thespians and the Thebans. "
    "<long pause> "
    "[slow, low, grave, the hinge of the story] On the last day, they moved out from the wall, into the wider part "
    "of the pass. <long pause> And there, <short pause> Herodotus says, <short pause> many Persians were driven into "
    "the sea... <short pause> and drowned. <long pause> "
    "[grave, plain, no drama] Leonidas was killed. <short pause> The last of the Greeks fell back to a small hill "
    "behind the wall, <breath> and died there, under a storm of arrows and thrown weapons. <long pause> "
    "[quieter, factual, a hint of wonder] In nineteen thirty-nine, an archaeologist dug on that hill, and found "
    "Persian arrowheads. <short pause> Lots of them. <long pause> "
    "[very slow, hushed] That hill is still here. <long pause> <long pause> The sea beside it is not.",
    # 5 How did the sea disappear?
    "[clear, confident, beginning to reveal the answer] So where did the sea go? <short pause> It didn't go "
    "anywhere. <long pause> The land came out to meet it. <long pause> "
    "[explaining simply, as to a friend] Rivers don't just carry water. <short pause> They carry soil, sand and "
    "rock, from the mountains. <breath> When a river reaches the sea, it drops that load. <short pause> Slowly... "
    "<short pause> the shoreline moves outward. <long pause> Back then, three smaller rivers ran into this gulf on "
    "their own. <short pause> Today, all three end in the Sperchios. <long pause> "
    "[a little wry, offering evidence] Two hundred years after the battle, the mud already ran far out to sea. "
    "<short pause> Pausanias says Athenian warships couldn't get close. <long pause> "
    "[precise, careful] Where the Sperchios comes in, the delta has grown about ten kilometres since the battle. "
    "<short pause> That's at the river's mouth, not at the pass. <long pause> But the pass had a second builder. "
    "<long pause> "
    "[slower, fascinated, almost tender] The hot springs that gave Thermopylae its name. <short pause> The hot "
    "gates. <breath> Their water carries dissolved limestone. <short pause> Where it meets the air, it leaves that "
    "stone behind... like scale inside a kettle. <long pause> Layer on layer. <short pause> Over centuries. "
    "<breath> At the pass, most of this rock formed after the battle, right on top of the battlefield. <long pause> "
    "[weighty, a quiet revelation] So the sea didn't just leave this battlefield. <long pause> The land itself was "
    "rebuilt. <long pause> "
    "[building, storytelling] Even so, a narrow strip along the shore survived, for more than two thousand years "
    "after the battle. <breath> Then, early in the eighteen hundreds, a branch of the Sperchios swung past "
    "Thermopylae, <short pause> and filled the shore in. <short pause> In geological terms, that was astonishingly "
    "fast. <long pause> "
    "[each date on its own breath, rising, the climax] Here it is, on today's map. <long pause> Four eighty BC. "
    "<long pause> Eighteen thirty. <long pause> Eighteen seventy-six. <long pause> And today. <long pause> "
    "[settling, reflective] The narrow strip between the mountain and the sea was gone. <short pause> In its place, "
    "a wide plain... <short pause> only about two hundred years old.",
    # 6 What is left
    "[quiet, intimate] So the ground where the Greeks fought is still here. <short pause> It's just underneath. "
    "<long pause> "
    "[slow, painting a picture] Stand near Kolonos Hill today, and look toward the springs, and you look up at a "
    "thick bank of spring rock. <breath> From the same spot in four eighty BC, you'd be looking down... "
    "<short pause> as much as twenty metres... <short pause> to the ground of the battle. <long pause> "
    "[solemn, plain, reading an inscription, never acted] On the hill stands a stone with the epitaph Herodotus "
    "recorded. <long pause> Foreigner, go tell the Spartans <short pause> that we lie here, <short pause> obedient "
    "to their commands. <long pause> "
    "[thoughtful, firm] The geologists put it plainly. <short pause> Reading this battle from today's landscape "
    "alone is bound to be misleading. <long pause> To see Thermopylae... <short pause> you have to put the sea back.",
    # 7 End
    "[warm, slow, reflective, closing] The men who fought here knew a landscape that no longer exists. <long pause> "
    "The mountain is still here. <short pause> Kolonos Hill is still here. <long pause> But the sea that once "
    "reached the battlefield has been pushed kilometres away. <long pause> And beneath these fields, <short pause> "
    "the old Thermopylae is still buried. <long pause> "
    "[a step lighter, inviting] Next, we go to Troy.",
]

TAG_SEC = {"short pause": 0.5, "long pause": 1.2, "breath": 0.4}
WPM = 130


def spoken_words(text):
    text = re.sub(r"\[[^\]]*\]|<[^>]*>", " ", text)
    return re.findall(r"[a-z0-9']+", text.lower().replace("’", "'"))


def check():
    """Every spoken word must be the script's word, in order."""
    assert len(VOICE) == len(SEGMENTS), "one voice passage per script segment"
    for (num, name, _, rows), voice in zip(SEGMENTS, VOICE):
        script = spoken_words(" ".join(r[0] for r in rows))
        said = spoken_words(voice)
        if script != said:
            for i, (a, b) in enumerate(zip(script, said)):
                if a != b:
                    raise SystemExit(f"segment {num}: word {i}: script '{a}' vs voice '{b}' "
                                     f"(...{' '.join(script[max(0, i - 5):i + 5])}...)")
            raise SystemExit(f"segment {num}: lengths differ ({len(script)} vs {len(said)})")


def seconds(text):
    tags = re.findall(r"<([^>]+)>", text)
    return len(spoken_words(text)) / WPM * 60 + sum(TAG_SEC.get(t, 0.4) for t in tags)


def main():
    check()
    out = HERE / "voice"
    out.mkdir(exist_ok=True)
    full = " <long pause> <long pause>\n\n".join(VOICE)
    test = " <long pause> <long pause>\n\n".join(VOICE[:2])
    (out / "style.txt").write_text(STYLE + "\n", encoding="utf-8")
    (out / "full_script.txt").write_text(full + "\n", encoding="utf-8")
    (out / "test_script.txt").write_text(test + "\n", encoding="utf-8")
    tw = len(spoken_words(test))
    tsec = seconds(test)
    fsec = seconds(full)
    tags = lambda t, k: len(re.findall(rf"<{k}>", t))  # noqa: E731
    sheet = f"""# Recording sheet: Thermopylae two-minute test (18 Dec 2026, TTS-optimised)

**What this is:** a test of pace and delivery before the timeline is locked (the owner's review, DIRECTIONS #68).
It is **not** the film's take: once the script is approved, the whole film is recorded in one paste
(`research/voice/full_script.txt`), so the voice is the same throughout. Save the test outside `audio/import/`, so
no build or voice lock ever uses it.

**What it covers:** segments 1-2 of script revision 2: the hook and "Was Herodotus wrong?", up to the first
reveal. {tw} words with {tags(test, 'short pause')} short pauses, {tags(test, 'long pause')} long pauses,
{tags(test, 'breath')} breaths and {len(re.findall(r'\[', test))} tone tags: about {int(tsec // 60)}:{int(tsec % 60):02d}
at 130 words a minute.

**How it is written for the voice** (the house method, `brand/ANIMATION_STYLE.md` section 8):
- each passage opens with a **tone tag in square brackets** (for example `[quiet, close, slightly ominous, slow]`):
  the model acts it and should not say it;
- `<short pause>`, `<long pause>` and `<breath>` set a human rhythm: a beat after each idea, a real silence after
  the big lines ("Many drowned.", "Fields.", the question, "a marsh.");
- punctuation does the small timing: full stops for beats, commas for small breaths, "..." for a held thought;
- the spoken words are exactly the script's (checked by `research/voice_script.py`), so nothing drifts.

Known risk (Six-Day War): the model sometimes **reads a bracketed tone tag aloud**. The transcript check catches it;
if it happens often, say so and the tone moves into the Style box.

Record in Google AI Studio:
- **Model:** gemini-3.8-flash-tts
- **Voice:** Charon

## Style box (paste exactly)

{STYLE}

## Text box (paste exactly)

{test}

## Save and send

Save it as `test.wav` and send it here in the chat, or put it in `projects/thermopylae_480bc/audio/test/` on the PC.

Claude then, without changing the file:
1. transcribes it offline and lists every word that differs from the text, and any tone tag read aloud;
2. measures the real pace (words a minute) and how long each pause tag actually lasts, and re-times the whole script
   from them, so the running time and the first reveal (planned at about 1:00) are known before anything is
   animated;
3. notes where the delivery follows or misses each tone tag.

Nothing is edited, trimmed or regenerated.
"""
    (HERE / "RECORDING_TEST.md").write_text(sheet, encoding="utf-8")
    print(f"words match the script; test {tw} words ~{tsec / 60:.1f} min; full film speech ~{fsec / 60:.1f} min")


if __name__ == "__main__":
    main()
