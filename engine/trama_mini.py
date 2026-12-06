"""
trama_mini — a reduced, illustrative mirror of the Cowork "TRAMA" engine.

This is NOT the production code. It is a ~150-line sketch of the idea, written for this
showcase: facts with sources, deterministic rules, self-closing signals, and a Delegate that
answers only from what a human has confirmed. Persistence, permissions, the rule catalogue,
thresholds and the UI are left out on purpose.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Callable, Iterable


# ── Facts ─────────────────────────────────────────────────────────────────────
@dataclass
class Fact:
    """A value about a project, never without a source and an author."""
    project: str
    key: str            # e.g. "zoning.max_height"
    value: str
    source: str         # e.g. "Zoning certificate no. 000, p. 2"
    author: str
    confirmed: bool = False
    at: datetime = field(default_factory=datetime.now)


class FactStore:
    """Current value per (project, key); a new value supersedes the old one, which stays in history."""

    def __init__(self) -> None:
        self._history: list[Fact] = []

    def set(self, fact: Fact) -> None:
        self._history.append(fact)

    def confirm(self, project: str, key: str, by: str) -> None:
        f = self.current(project, key)
        if f:
            f.confirmed, f.author = True, by

    def current(self, project: str, key: str) -> Fact | None:
        for f in reversed(self._history):
            if f.project == project and f.key == key:
                return f
        return None

    def confirmed(self, project: str) -> dict[str, Fact]:
        out: dict[str, Fact] = {}
        for f in self._history:
            if f.project == project:
                out[f.key] = f
        return {k: f for k, f in out.items() if f.confirmed}


# ── Rules → signals ───────────────────────────────────────────────────────────
@dataclass
class Signal:
    fingerprint: str    # stable identity: the same cause never opens two signals
    title: str
    owner: str          # every signal has a person responsible for it
    evidence: str
    open: bool = True


# A rule is a pure function of the state: same inputs, same signals. No model in the loop.
Rule = Callable[["State"], Iterable[Signal]]


@dataclass
class State:
    facts: FactStore
    owners: dict[str, str]                      # project → responsible person
    proposals: dict[str, dict[str, float]]      # project → proposed volume (e.g. height, floors)


def rule_height_within_zoning(s: State) -> Iterable[Signal]:
    for project, prop in s.proposals.items():
        limit = s.facts.confirmed(project).get("zoning.max_height")
        if limit and prop.get("height", 0) > float(limit.value):
            yield Signal(
                fingerprint=f"height|{project}",
                title=f"{project}: proposed height exceeds the zoning limit",
                owner=s.owners.get(project, "principal"),
                evidence=f"{prop['height']} m vs {limit.value} m — {limit.source}",
            )


class Network:
    """Runs every rule on each change; opens new signals and closes the ones whose cause is gone."""

    def __init__(self, rules: list[Rule]) -> None:
        self.rules = rules
        self.signals: dict[str, Signal] = {}

    def tick(self, state: State) -> None:
        live = {sig.fingerprint: sig for rule in self.rules for sig in rule(state)}
        for fp, sig in live.items():
            self.signals.setdefault(fp, sig).open = True
        for fp, sig in self.signals.items():
            if fp not in live:
                sig.open = False                 # closes by itself — nobody has to tick a box

    def open_signals(self) -> list[Signal]:
        return [s for s in self.signals.values() if s.open]


# ── The Delegate ──────────────────────────────────────────────────────────────
@dataclass
class Directive:
    topic: str
    text: str
    confirmed: bool


@dataclass
class Answer:
    text: str
    grounded: bool       # False → the question goes to the principal's desk


class Delegate:
    """Answers the team only from confirmed directives and confirmed facts. Otherwise: escalate."""

    def __init__(self, directives: list[Directive], facts: FactStore) -> None:
        self.directives, self.facts = directives, facts
        self.desk: list[str] = []                 # questions waiting for a human

    def ask(self, question: str, project: str | None = None) -> Answer:
        q = question.lower()
        for d in self.directives:
            if d.confirmed and any(w in q for w in d.topic.lower().split()):
                return Answer(f"{d.text} (directive: {d.topic})", True)
        if project:
            for key, f in self.facts.confirmed(project).items():
                if key.split(".")[-1].replace("_", " ") in q:
                    return Answer(f"{f.value} — source: {f.source}", True)
        self.desk.append(question)
        return Answer("No confirmed position on record. Sent to the principal.", False)

    def keep_as_directive(self, topic: str, text: str) -> None:
        """A principal's reply can become a directive, so the next answer is grounded."""
        self.directives.append(Directive(topic, text, confirmed=True))
