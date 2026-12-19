export interface Suspect {
  id: string;
  name: string;
  role: string;
  culprit?: boolean;
  /** What the character knows and will talk about. */
  knows: string;
  /** What the character hides; only the guilty have one. Never sent to the browser. */
  secret: string;
  manner: string;
}

export interface Clue {
  id: string;
  title: string;
  /** Which suspects can let this clue slip. */
  suspects: string[];
  /** Words in a question or answer that reveal the clue. */
  triggers: string[];
  /** The supporting line, quoted from the story. */
  quote: string;
  /** Key clues count towards the score when mentioned in the accusation. */
  key: boolean;
  reasonWords: string[];
}

export interface Case {
  id: string;
  title: string;
  difficulty: string;
  brief: string;
  suspects: Suspect[];
  clues: Clue[];
  solution: { culprit: string; accomplices: string[]; explanation: string; quote: string };
  /** Story text before the reveal, split into passages. */
  passages: string[];
}

export interface Turn {
  question: string;
  answer: string;
}
