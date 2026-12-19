import { describe, expect, it } from "vitest";
import { findCase } from "../src/cases";
import { buildMessages, cleanAnswer, cleanHistory, cluesRevealed, publicCase, scoreAccusation } from "../src/game";

const band = findCase("speckled-band")!;
const roylott = band.suspects.find((s) => s.id === "grimesby-roylott")!;
const helen = band.suspects.find((s) => s.id === "helen-stoner")!;

describe("what the browser sees", () => {
  it("never includes the culprit, secrets, triggers or solution", () => {
    const text = JSON.stringify(publicCase(band));
    expect(text).not.toContain("swamp adder");
    expect(text).not.toContain("culprit");
    expect(text).not.toContain("triggers");
    expect(text).not.toContain(band.solution.explanation);
  });
});

describe("suspect prompts", () => {
  it("tells only the guilty party to hide their secret and never confess", () => {
    const guilty = buildMessages(band, roylott, "Where were you that night?", [])[0]!.content;
    const innocent = buildMessages(band, helen, "Where were you that night?", [])[0]!.content;
    expect(guilty).toContain("Never confess");
    expect(guilty).toContain("swamp adder");
    expect(innocent).not.toContain("swamp adder");
    expect(innocent).toContain("You are innocent");
  });

  it("treats an accomplice as guilty too", () => {
    const league = findCase("red-headed-league")!;
    const ross = league.suspects.find((s) => s.id === "duncan-ross")!;
    const prompt = buildMessages(league, ross, "Why was the League closed?", [])[0]!.content;
    expect(prompt).toContain("Never confess");
    expect(prompt).not.toContain("You are innocent");
  });

  it("includes retrieved story passages and prior turns", () => {
    const messages = buildMessages(band, helen, "Tell me about the whistle", [{ question: "Hello", answer: "Good day." }]);
    expect(messages[0]!.content).toMatch(/\[1\] .*whistle/is);
    expect(messages.map((m) => m.role)).toEqual(["system", "user", "assistant", "user"]);
    expect(messages.at(-1)!.content).toBe("Tell me about the whistle");
  });

  it("keeps only recent, well-formed history of limited length", () => {
    const history = [...Array(10)].map((_, i) => ({ question: `q${i}`, answer: "a".repeat(5000) }));
    const cleaned = cleanHistory([...history, { question: 1 }, "junk"]);
    expect(cleaned).toHaveLength(6);
    expect(cleaned[0]!.question).toBe("q4");
    expect(cleaned[0]!.answer.length).toBeLessThanOrEqual(700);
    expect(cleanHistory("nope")).toEqual([]);
  });
});

describe("answers", () => {
  it("drops a name label and surrounding quotes", () => {
    expect(cleanAnswer('Dr. Grimesby Roylott: "Get out of my house!"', roylott)).toBe("Get out of my house!");
    expect(cleanAnswer("**Roylott:** Begone.", roylott)).toBe("Begone.");
  });

  it("copes with empty or odd replies", () => {
    expect(cleanAnswer(undefined, roylott)).toBe("…");
    expect(cleanAnswer("x ".repeat(1000), roylott).length).toBeLessThanOrEqual(701);
  });
});

describe("clue notebook", () => {
  it("unlocks a clue when the right suspect touches on it", () => {
    const clues = cluesRevealed(band, "helen-stoner", "Did you hear anything at night?", "Only a low whistle, sir, at three.");
    expect(clues.map((c) => c.id)).toEqual(["whistle"]);
    expect(clues[0]!.quote).toContain("low, clear whistle");
  });

  it("doesn't unlock a clue from someone who couldn't know it", () => {
    expect(cluesRevealed(band, "gipsy-leader", "the whistle?", "I heard a whistle")).toEqual([]);
  });

  it("matches whole words only", () => {
    expect(cluesRevealed(band, "helen-stoner", "Are you well?", "Quite.").map((c) => c.id)).not.toContain("money");
  });
});

describe("accusations", () => {
  it("gives full marks for the culprit with every key clue", () => {
    const result = scoreAccusation(band, "grimesby-roylott",
      "He wanted the marriage money, sent a snake from India through the ventilator and down the dummy bell rope, and called it back with a whistle.");
    expect(result.correct).toBe(true);
    expect(result.score).toBe(100);
    expect(result.missed).toEqual([]);
  });

  it("gives 40 for the right person with no reasons, and lists what was missed", () => {
    const result = scoreAccusation(band, "grimesby-roylott", "Just a hunch.");
    expect(result.score).toBe(40);
    expect(result.missed.length).toBe(band.clues.filter((c) => c.key).length);
  });

  it("gives partial credit for an accomplice and halves reasoning for the wrong person", () => {
    const league = findCase("red-headed-league")!;
    expect(scoreAccusation(league, "duncan-ross", "").score).toBe(15);
    const wrong = scoreAccusation(band, "gipsy-leader", "the whistle and the ventilator");
    expect(wrong.correct).toBe(false);
    expect(wrong.score).toBeLessThan(40);
    expect(wrong.culprit).toBe("Dr. Grimesby Roylott");
  });
});
