import { describe, expect, it } from "vitest";
import { CASES } from "../src/cases";

describe("case files", () => {
  it("has the three starting cases", () => {
    expect(CASES.map((c) => c.id)).toEqual(["blue-carbuncle", "speckled-band", "red-headed-league"]);
  });

  for (const game of CASES) {
    describe(game.id, () => {
      const story = game.passages.join(" ");

      it("has exactly one culprit, who is the solution", () => {
        const culprits = game.suspects.filter((s) => s.culprit);
        expect(culprits.map((s) => s.id)).toEqual([game.solution.culprit]);
      });

      it("gives suspects only the story before the reveal", () => {
        expect(story.length).toBeGreaterThan(10_000);
        expect(story).not.toContain(game.solution.quote.slice(0, 40));
      });

      it("has at least three key clues, each findable from some suspect", () => {
        const key = game.clues.filter((c) => c.key);
        expect(key.length).toBeGreaterThanOrEqual(3);
        for (const clue of key) {
          expect(clue.suspects.length, clue.id).toBeGreaterThan(0);
          expect(clue.reasonWords.length, clue.id).toBeGreaterThan(0);
        }
      });
    });
  }
});
