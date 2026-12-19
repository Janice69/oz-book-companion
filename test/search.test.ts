import { describe, expect, it } from "vitest";
import { PassageIndex, terms } from "../src/search";

describe("search", () => {
  it("groups simple word variants and drops filler words", () => {
    expect(terms("Who whistled? The whistles!")).toEqual(["whistl", "whistl"]);
  });

  it("finds the passage that shares the question's words", () => {
    const index = new PassageIndex(["The goose was fat.", "A low whistle in the night.", "The cellar was dark."]);
    expect(index.search("did you hear a whistle", 1)).toEqual(["A low whistle in the night."]);
  });

  it("returns nothing when no words match", () => {
    expect(new PassageIndex(["The goose was fat."]).search("bicycle", 3)).toEqual([]);
  });
});
