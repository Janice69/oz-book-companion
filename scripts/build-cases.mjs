// Builds src/generated/cases.json from the book and cases/cases.json.
// Each case gets the passages of its story up to the reveal, so suspects can't
// read the ending. Fails loudly if a quote or marker isn't in the story.
import { mkdirSync, readFileSync, writeFileSync } from "node:fs";

const root = new URL("..", import.meta.url);
const squash = (text) => text.replace(/\s+/g, " ").trim();
const book = readFileSync(new URL("cases/adventures-of-sherlock-holmes.txt", root), "utf8").replace(/\r\n/g, "\n");
const cases = JSON.parse(readFileSync(new URL("cases/cases.json", root), "utf8"));
const PASSAGE_WORDS = 120;

function slice(text, from, to, label) {
  const start = text.indexOf(from);
  const end = text.indexOf(to, start + 1);
  if (start < 0 || end < 0) throw new Error(`${label}: story markers not found`);
  return text.slice(start, end);
}

// Position of a quote in the original text, letting line breaks fall anywhere.
function find(text, marker, label) {
  const pattern = squash(marker).split(" ").map((w) => w.replace(/[.*+?^${}()|[\]\\]/g, "\\$&")).join("\\s+");
  const at = text.search(new RegExp(pattern));
  if (at < 0) throw new Error(`${label}: not found in the story: ${marker}`);
  return at;
}

function toPassages(story) {
  // Paragraphs, merged until each passage holds about PASSAGE_WORDS words.
  const paragraphs = story.split(/\n\s*\n/).map(squash).filter(Boolean);
  const passages = [];
  let current = [];
  for (const paragraph of paragraphs) {
    current.push(paragraph);
    if (current.join(" ").split(" ").length >= PASSAGE_WORDS) {
      passages.push(current.join("\n"));
      current = [];
    }
  }
  if (current.length) passages.push(current.join("\n"));
  return passages;
}

const built = cases.map((c) => {
  const story = slice(book, c.story.start, c.story.end, c.id);
  const revealAt = find(story, c.story.revealAt, `${c.id} reveal marker`);
  for (const clue of c.clues) find(story, clue.quote, `${c.id} clue ${clue.id}`);
  find(story, c.solution.quote, `${c.id} solution quote`);
  const ids = new Set(c.suspects.map((s) => s.id));
  for (const id of [c.solution.culprit, ...c.solution.accomplices, ...c.clues.flatMap((k) => k.suspects)]) {
    if (!ids.has(id)) throw new Error(`${c.id}: unknown suspect ${id}`);
  }
  // Keep only the part of the story before the reveal for interrogations.
  const beforeReveal = story.slice(0, revealAt);
  return { ...c, passages: toPassages(beforeReveal) };
});

mkdirSync(new URL("src/generated/", root), { recursive: true });
writeFileSync(new URL("src/generated/cases.json", root), JSON.stringify(built));
console.log(built.map((c) => `${c.id}: ${c.passages.length} passages`).join("\n"));
