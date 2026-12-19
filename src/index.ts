/** Cloudflare Worker: the game API under /api/, the page from public/. */
import { CASES, findCase } from "./cases";
import {
  MAX_QUESTION_LENGTH,
  MAX_REASONING_LENGTH,
  buildMessages,
  cleanAnswer,
  cleanHistory,
  cluesRevealed,
  publicCase,
  scoreAccusation,
} from "./game";

export interface Env {
  AI: Ai;
  ASSETS: Fetcher;
  AI_MODEL: string;
  QUESTION_LIMITER?: RateLimit;
}

const json = (body: unknown, status = 200) =>
  new Response(JSON.stringify(body), { status, headers: { "content-type": "application/json; charset=utf-8" } });
const problem = (status: number, message: string) => json({ error: message }, status);

async function readJson(request: Request): Promise<Record<string, unknown> | null> {
  try {
    const body = await request.json();
    return body && typeof body === "object" ? (body as Record<string, unknown>) : null;
  } catch {
    return null;
  }
}

async function ask(request: Request, env: Env): Promise<Response> {
  const body = await readJson(request);
  const game = findCase(body?.caseId);
  const suspect = game?.suspects.find((s) => s.id === body?.suspectId);
  const question = typeof body?.question === "string" ? body.question.trim() : "";
  if (!game || !suspect) return problem(404, "That case or person doesn't exist.");
  if (!question) return problem(400, "Ask a question first.");
  if (question.length > MAX_QUESTION_LENGTH) return problem(400, `Keep questions under ${MAX_QUESTION_LENGTH} characters.`);

  if (env.QUESTION_LIMITER) {
    const visitor = request.headers.get("cf-connecting-ip") ?? "unknown";
    const { success } = await env.QUESTION_LIMITER.limit({ key: visitor });
    if (!success) return problem(429, "Slow down, detective. Try again in a minute.");
  }

  const messages = buildMessages(game, suspect, question, cleanHistory(body?.history));
  let raw: unknown;
  try {
    const result = (await env.AI.run(env.AI_MODEL as keyof AiModels, { messages, max_tokens: 180, temperature: 0.6 } as never)) as {
      response?: unknown;
    };
    raw = result?.response;
  } catch (error) {
    console.error("Workers AI request failed", error instanceof Error ? error.message : "unknown error");
    return problem(502, `${suspect.name} is too flustered to answer. Try again.`);
  }
  const answer = cleanAnswer(raw, suspect);
  return json({ answer, clues: cluesRevealed(game, suspect.id, question, answer) });
}

async function accuse(request: Request): Promise<Response> {
  const body = await readJson(request);
  const game = findCase(body?.caseId);
  if (!game) return problem(404, "That case doesn't exist.");
  if (!game.suspects.some((s) => s.id === body?.suspectId)) return problem(400, "Choose someone to accuse.");
  const reasoning = typeof body?.reasoning === "string" ? body.reasoning.slice(0, MAX_REASONING_LENGTH) : "";
  return json(scoreAccusation(game, body?.suspectId as string, reasoning));
}

export default {
  async fetch(request: Request, env: Env): Promise<Response> {
    const { pathname } = new URL(request.url);
    if (pathname === "/api/cases" && request.method === "GET") return json(CASES.map(publicCase));
    const match = pathname.match(/^\/api\/cases\/([a-z0-9-]+)$/);
    if (match && request.method === "GET") {
      const game = findCase(match[1]);
      return game ? json(publicCase(game)) : problem(404, "That case doesn't exist.");
    }
    if (pathname === "/api/ask" && request.method === "POST") return ask(request, env);
    if (pathname === "/api/accuse" && request.method === "POST") return accuse(request);
    if (pathname.startsWith("/api/")) return problem(404, "Not found.");
    return env.ASSETS.fetch(request);
  },
} satisfies ExportedHandler<Env>;
