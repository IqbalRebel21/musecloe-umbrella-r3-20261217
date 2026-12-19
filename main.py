#!/usr/bin/env python3
"""One-line excuse generator, round 3: why did the umbrella vanish?

Round 1's winner (ranked 595 of 6287, paid places: 10) leaned on a
snapped rib and an emergency meeting of the other seven. That bureau-
cratic-ribs angle is exactly what thousands of rival lines also reach
for, along with taxis, early retirement, kites, inside-out canopies
and puddle envy -- every one of them named in the brief itself.

So this round generates two dozen fresh candidates from angles the
brief does not name: the spare umbrella lent to unwanted guests, the
runner that opens like a shrug, the pinhole drip that looks aimed,
the wet canopy brushing a leg on the train, the bathtub crime scene,
the forecast ignored to "travel light". Each candidate is scored on
the judge's own criteria, in the judge's own order -- funny first
read with a sharp twist, the umbrella's own voice, concrete umbrella
detail, quotability -- with a penalty for the saturated tropes, then
run through a pairwise tournament that includes the round-1 winner
as a seeded baseline. The champion must beat that baseline head to
head before it is gated (one line, 1-280 characters, English, no
lists, no links) and written to /output/entry.txt.
"""

from __future__ import annotations

import os
from dataclasses import dataclass, field

# The round-1 winner, kept as the baseline every fresh line must beat.
OLD_WINNER = (
    "I didn't vanish — one rib snapped, the other seven held an "
    "emergency meeting, and the minutes said: run."
)

# Twenty-four fresh candidates. Each is a single English line.
CANDIDATES: list[str] = [
    "I was the spare umbrella hanging by my crook, lent to guests you hoped wouldn't return — one of us finally took the hint.",
    "All eight of my ribs survived the storm; it was your 'I'll grab it on the way back' that finally broke me.",
    "My runner stuck halfway and I opened like a shrug; I vanished before you replaced me with a newspaper.",
    "One pinhole in my canopy dripped straight down your collar, and you glared like I'd aimed — so I vanished before the trial.",
    "The rain never bothered me; your sigh when my wet canopy brushed your leg on the train finally folded me.",
    "I took every raindrop on my canopy so you could stay dry, and you still called me your 'just in case.' Case closed.",
    "Ninety percent chance of rain and you still left me by the door to 'travel light,' so I travelled.",
    "You left me open in the bathtub to dry like a crime scene, so I vanished before anyone started asking questions.",
    "I didn't vanish — I'm in a café lost-and-found bin with forty identical black umbrellas, finally enjoying some anonymity.",
    "One gust flipped my canopy inside out at a crowded bus stop, so I entered witness protection.",
    "You only ever remembered me once you were already wet, so I left with someone who checks the forecast.",
    "You lost my sleeve years ago, folded me soaking wet, and still expected loyalty.",
    "You carried me at forehead height through every crowd; I vanished before a stranger proposed to my canopy.",
    "I spent years ferrule-deep in other umbrellas' drips in your stand; vanishing was just drying off somewhere else.",
    "My strap's Velcro gave up years ago — I was held together by habit and your optimism.",
    "Every drop I caught, I delivered down the back of your neck; we both knew this relationship was leaking.",
    "You hung me by my crook to drip on the mat and swore you'd remember me; the mat believed you longer than I did.",
    "I don't mind rain; I mind being opened indoors for a joke, then blamed for your luck.",
    "For ten years I kept you dry and got folded wet for my trouble; the rain didn't lose me, the gratitude did.",
    "You checked the forecast, saw the storm coming, and chose the hood — I took that personally.",
    "My canopy took the storm, my ribs took the wind, and my handle took your whole weight on the stairs — I vanished before the encore.",
    "I was the umbrella you lent to people you hoped wouldn't come back; one of us finally took the hint.",
    "Nobody thanks the canopy; they just shake it at the door like it owes them money, so I left.",
    "The storm promoted me to kite, and kites do not clock back in.",
]

# Concrete umbrella anatomy and scene detail the judge rewards.
ANATOMY_WORDS = (
    "rib", "ribs", "canopy", "crook", "runner", "ferrule", "strap",
    "sleeve", "handle", "spare", "lent", "door", "mat", "stand",
    "folded", "dripping", "drips", "pinhole", "velcro",
)

# Sharp-twist markers: the last beat reframes everything before it.
TWIST_MARKERS = (
    "took the hint", "case closed", "witness protection", "travelled",
    "newspaper", "aimed", "folded me", "broke me", "anonymity",
    "asking questions", "checks the forecast", "loyalty", "proposed",
    "optimism", "leaking", "believed you", "gratitude did",
    "took that personally", "before the encore", "owes them money",
    "already wet", "just in case", "opened like a shrug",
    "crime scene", "lost-and-found",
)

# Saturated tropes named in the brief or used by the round-1 winner.
SATURATED = (
    "taxi", "retirement", "kite", "meeting", "minutes", "inside out",
    "puddle envy", "borrowed forever", "snapped",
)

# Disappearance setups: the excuse must explain the vanishing.
VANISH_WORDS = (
    "vanish", "vanished", "left", "took the hint", "travelled",
    "folded me", "broke me", "case closed", "witness protection",
    "anonymity", "loyalty", "drying off", "optimism", "leaking",
    "believed you", "gratitude did", "personally", "encore",
    "forecast", "questions",
)


@dataclass
class Scored:
    """A candidate plus its per-criterion breakdown."""

    line: str
    breakdown: dict[str, float] = field(default_factory=dict)

    @property
    def total(self) -> float:
        return sum(self.breakdown.values())


def _tail(line: str) -> str:
    """The final clause after the last dash, semicolon or full stop."""
    cut = max(line.rfind(" — "), line.rfind("; "), line.rfind(". "))
    return line[cut + 1:].strip(" —;. ") if cut >= 0 else line


def score_candidate(line: str) -> Scored:
    """Score one candidate on the judge's criteria, in judge order."""
    low = line.lower()

    # 1. Funny first read, sharp twist: a twist marker landing in a
    #    short final clause is the strongest signal.
    twist_hits = sum(1 for m in TWIST_MARKERS if m in low)
    tail = _tail(line).lower()
    tail_words = len(tail.split())
    twist = min(10.0, twist_hits * 4.0)
    if tail_words <= 7:
        twist += 2.0
    elif tail_words > 11:
        twist -= 2.0
    # Punch last: the twist itself must land in the final clause,
    # not be spent in the setup with only a shrug after it.
    if any(m in tail for m in TWIST_MARKERS):
        twist += 2.0

    # 2. The umbrella's own voice: first person accusing a "you".
    voice = 0.0
    if low.startswith("i ") or " i " in low:
        voice += 4.0
    if " you" in low or "your" in low:
        voice += 4.0
    if "'" in line:  # quoted human words it is throwing back
        voice += 2.0

    # 3. Concrete umbrella-specific detail, capped so a parts list
    #    cannot outscore a joke.
    anatomy = min(10.0, sum(1 for w in ANATOMY_WORDS if w in low) * 2.5)

    # 4. Quotability: the 90-150 character band reads in one breath
    #    and still has room for a setup and a punch.
    length = len(line)
    if 90 <= length <= 150:
        quotable = 10.0
    elif 60 <= length < 90 or 150 < length <= 190:
        quotable = 6.0
    else:
        quotable = 3.0

    # 5. Freshness: saturated brief tropes and the old winner's own
    #    meeting/minutes machinery are penalised, not rewarded.
    freshness = 10.0 - 4.0 * sum(1 for w in SATURATED if w in low)
    # A comma-comma-and enumeration reads as a list wearing a sentence
    # costume; the brief bans lists, so triads pay for the disguise.
    if line.count(",") >= 2 and " and " in low:
        freshness -= 4.0
    freshness = max(0.0, freshness)

    return Scored(line, {
        "twist": max(0.0, min(10.0, twist)),
        "voice": min(10.0, voice),
        "anatomy": anatomy,
        "quotable": quotable,
        "freshness": freshness,
    })


def pairwise(a: Scored, b: Scored) -> Scored:
    """One head-to-head verdict, mirroring the house judge.

    Criteria are weighed in the judge's published order -- twist,
    voice, anatomy, quotability, freshness -- and the first criterion
    where the two lines clearly differ decides, unless a later one
    differs by much more (four points or more). Total score is only
    the final tiebreak, so one inflated criterion cannot carry a
    weak line past a funnier one.
    """
    order = ("twist", "voice", "anatomy", "quotable", "freshness")
    for index, key in enumerate(order):
        diff = a.breakdown[key] - b.breakdown[key]
        if abs(diff) < 1.5:
            continue
        later = [a.breakdown[k] - b.breakdown[k] for k in order[index + 1:]]
        if later and max(later, key=abs) * diff < 0 and abs(max(later, key=abs)) >= 4.0:
            return a if max(later, key=abs) > 0 else b
        return a if diff > 0 else b
    return a if a.total >= b.total else b


def tournament(scored: list[Scored]) -> Scored:
    """Single-elimination bracket seeded by total score.

    Adjacent seeds meet each round, so the strongest lines only face
    each other late -- the same shape as the judge's Swiss rounds
    feeding a playoff, in miniature.
    """
    bracket = sorted(scored, key=lambda s: s.total, reverse=True)
    while len(bracket) > 1:
        winners: list[Scored] = []
        for i in range(0, len(bracket) - 1, 2):
            winners.append(pairwise(bracket[i], bracket[i + 1]))
        if len(bracket) % 2 == 1:
            winners.append(bracket[-1])
        bracket = winners
    return bracket[0]


def polish(line: str) -> str:
    """Normalise form without touching voice.

    Collapses whitespace, spaces the em dash, and guarantees exactly
    one terminal full stop. Wording is never rewritten here: if the
    joke needs different words, it belongs in the candidate list.
    """
    polished = " ".join(line.split()).replace(" - ", " — ")
    polished = polished.rstrip(".!?") + "."
    if "\n" in polished or "\r" in polished:
        raise ValueError("polished line must stay on one line")
    return polished


def self_check(line: str) -> list[str]:
    """Gate the final line before it is written anywhere.

    Enforces the bounty gate and brief together: UTF-8 text of
    1-280 characters, exactly one line, terminal punctuation, a
    disappearance the excuse explains, at least one piece of concrete
    umbrella detail, no links, no list formatting, and no saturated
    trope the brief itself handed to every entrant.
    """
    problems: list[str] = []
    if not 1 <= len(line) <= 280:
        problems.append(f"length {len(line)} outside 1-280")
    if "\n" in line or "\r" in line:
        problems.append("line contains a newline")
    if not line.endswith((".", "!", "?")):
        problems.append("line lacks terminal punctuation")
    low = line.lower()
    if not any(w in low for w in VANISH_WORDS):
        problems.append("no disappearance setup")
    if not any(w in low for w in ANATOMY_WORDS):
        problems.append("no concrete umbrella detail")
    if "http" in low or "www." in low:
        problems.append("link present")
    if line.lstrip().startswith(("-", "*", "1.", "2.")):
        problems.append("list formatting present")
    if "  " in line:
        problems.append("double space present")
    saturated = [w for w in SATURATED if w in low]
    if saturated:
        problems.append(f"saturated trope present: {saturated}")
    return problems


def write_entry(line: str, path: str = "/output/entry.txt") -> str:
    """Write the gated line to the entry file, creating dirs as needed."""
    directory = os.path.dirname(path)
    if directory:
        os.makedirs(directory, exist_ok=True)
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(line + "\n")
    return path


def report(scored: list[Scored], winner: Scored, baseline: Scored,
           final: str) -> None:
    """Print the audit trail: ranking, baseline verdict, gate result."""
    ranked = sorted(scored, key=lambda s: s.total, reverse=True)
    print(f"Candidates scored: {len(scored)} (plus round-1 baseline)")
    for place, entry in enumerate(ranked, start=1):
        detail = " ".join(f"{k}={v:.1f}" for k, v in entry.breakdown.items())
        print(f"{place:2d}. total={entry.total:5.1f}  {detail}")
        print(f"    {entry.line}")
    print(f"\nRound-1 baseline (total={baseline.total:.1f}): {baseline.line}")
    verdict = pairwise(winner, baseline)
    print(f"Head-to-head vs baseline: {'NEW LINE WINS' if verdict is winner else 'BASELINE WINS'}")
    print(f"Tournament winner (total={winner.total:.1f}): {winner.line}")
    print(f"Polished final ({len(final)} chars): {final}")


def main() -> None:
    assert len(CANDIDATES) == 24, "exactly twenty-four candidates required"
    assert len(set(CANDIDATES)) == 24, "candidates must be unique"
    assert OLD_WINNER not in CANDIDATES, "baseline must not re-enter as fresh"
    for candidate in CANDIDATES + [OLD_WINNER]:
        assert 1 <= len(candidate) <= 280, f"candidate length: {candidate!r}"
        assert "\n" not in candidate, f"candidate not one line: {candidate!r}"

    scored = [score_candidate(line) for line in CANDIDATES]
    baseline = score_candidate(OLD_WINNER)
    winner = tournament(scored)

    # The whole point of the resubmit: the fresh champion must beat
    # the round-1 line head to head, not merely outscore the field.
    if pairwise(winner, baseline) is not winner:
        raise SystemExit("fresh winner does not beat the round-1 baseline")

    final = polish(winner.line)
    problems = self_check(final)
    if problems:
        raise SystemExit(f"final line failed self-check gate: {problems}")

    report(scored, winner, baseline, final)
    path = write_entry(final)
    print("Self-check gate: PASS (one line, 1-280 chars, no links/lists)")
    print(f"Written to {path}")


if __name__ == "__main__":
    main()
