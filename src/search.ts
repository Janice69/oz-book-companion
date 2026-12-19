/** BM25 keyword search: finds the story passages most related to a question. */

const STOP_WORDS = new Set(
  ("a an the is are was were be been to of in on at for from and or with what who where when why how " +
    "does do did can could would should tell me about please it its his her their they he she i you your " +
    "my this that which there have has had not no but so if then than as by any some").split(" "),
);

export function terms(text: string): string[] {
  return (text.toLowerCase().match(/[a-z]+/g) ?? [])
    .filter((word) => word.length > 1 && !STOP_WORDS.has(word))
    .map((word) => word.replace(/(?:ing|ed|es|s)$/, "").replace(/e$/, ""));
}

export class PassageIndex {
  private readonly counts: Map<string, number>[];
  private readonly lengths: number[];
  private readonly average: number;
  private readonly documentFrequency = new Map<string, number>();

  constructor(private readonly passages: string[]) {
    this.counts = passages.map((passage) => {
      const counts = new Map<string, number>();
      for (const term of terms(passage)) counts.set(term, (counts.get(term) ?? 0) + 1);
      return counts;
    });
    this.lengths = this.counts.map((counts) => [...counts.values()].reduce((a, b) => a + b, 0));
    this.average = Math.max(1, this.lengths.reduce((a, b) => a + b, 0) / Math.max(1, passages.length));
    for (const counts of this.counts) {
      for (const term of counts.keys()) this.documentFrequency.set(term, (this.documentFrequency.get(term) ?? 0) + 1);
    }
  }

  /** The best `limit` passages for the query, best first, skipping ones with no shared words. */
  search(query: string, limit = 3): string[] {
    const queryTerms = [...new Set(terms(query))];
    const total = this.passages.length;
    const scored = this.counts.map((counts, index) => {
      let score = 0;
      for (const term of queryTerms) {
        const frequency = counts.get(term) ?? 0;
        if (!frequency) continue;
        const df = this.documentFrequency.get(term) ?? 0;
        const idf = Math.log(1 + (total - df + 0.5) / (df + 0.5));
        const lengthRatio = (this.lengths[index] ?? 0) / this.average;
        score += (idf * frequency * 2.2) / (frequency + 1.2 * (0.25 + 0.75 * lengthRatio));
      }
      return { index, score };
    });
    return scored
      .filter((item) => item.score > 0)
      .sort((a, b) => b.score - a.score)
      .slice(0, limit)
      .map((item) => this.passages[item.index] ?? "");
  }
}
