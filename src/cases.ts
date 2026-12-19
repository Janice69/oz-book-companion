import data from "./generated/cases.json";
import type { Case } from "./types";

export const CASES = data as Case[];

export function findCase(id: unknown): Case | undefined {
  return CASES.find((game) => game.id === id);
}
