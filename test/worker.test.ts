import { describe, expect, it, vi } from "vitest";
import worker, { type Env } from "../src/index";

function makeEnv(reply: unknown = { response: "I heard a low whistle, sir." }, allowed = true) {
  const run = vi.fn(async () => {
    if (reply instanceof Error) throw reply;
    return reply;
  });
  const env = {
    AI: { run } as unknown as Ai,
    ASSETS: { fetch: vi.fn(async () => new Response("page")) } as unknown as Fetcher,
    AI_MODEL: "@cf/test/model",
    QUESTION_LIMITER: { limit: vi.fn(async () => ({ success: allowed })) } as unknown as RateLimit,
  } satisfies Env;
  return { env, run };
}

const call = (env: Env, path: string, body?: unknown) =>
  worker.fetch(
    new Request(`https://game.test${path}`, body === undefined ? {} : { method: "POST", body: JSON.stringify(body) }),
    env,
  );

describe("worker API", () => {
  it("lists cases without solutions", async () => {
    const response = await call(makeEnv().env, "/api/cases");
    const cases = (await response.json()) as { id: string; suspects: unknown[] }[];
    expect(cases).toHaveLength(3);
    expect(JSON.stringify(cases)).not.toMatch(/culprit|secret|solution/);
  });

  it("answers a question in character and reports clues", async () => {
    const { env, run } = makeEnv();
    const response = await call(env, "/api/ask", { caseId: "speckled-band", suspectId: "helen-stoner", question: "What did you hear?" });
    expect(response.status).toBe(200);
    const body = (await response.json()) as { answer: string; clues: { id: string }[] };
    expect(body.answer).toBe("I heard a low whistle, sir.");
    expect(body.clues.map((c) => c.id)).toEqual(["whistle"]);
    expect(run).toHaveBeenCalledWith("@cf/test/model", expect.objectContaining({ max_tokens: 180 }));
  });

  it("rejects unknown suspects, blank and over-long questions", async () => {
    const { env, run } = makeEnv();
    expect((await call(env, "/api/ask", { caseId: "speckled-band", suspectId: "watson", question: "Hi" })).status).toBe(404);
    expect((await call(env, "/api/ask", { caseId: "speckled-band", suspectId: "helen-stoner", question: "  " })).status).toBe(400);
    expect((await call(env, "/api/ask", { caseId: "speckled-band", suspectId: "helen-stoner", question: "x".repeat(301) })).status).toBe(400);
    expect((await call(env, "/api/ask", "not json")).status).toBe(404);
    expect(run).not.toHaveBeenCalled();
  });

  it("stops visitors who ask too fast, before calling the AI", async () => {
    const { env, run } = makeEnv(undefined, false);
    const response = await call(env, "/api/ask", { caseId: "speckled-band", suspectId: "helen-stoner", question: "Hi" });
    expect(response.status).toBe(429);
    expect(run).not.toHaveBeenCalled();
  });

  it("explains when the AI service fails", async () => {
    const quiet = vi.spyOn(console, "error").mockImplementation(() => {});
    const response = await call(makeEnv(new Error("down")).env, "/api/ask", { caseId: "speckled-band", suspectId: "helen-stoner", question: "Hi" });
    expect(response.status).toBe(502);
    quiet.mockRestore();
  });

  it("scores an accusation", async () => {
    const response = await call(makeEnv().env, "/api/accuse", { caseId: "blue-carbuncle", suspectId: "james-ryder", reasoning: "He was alone in the dressing room." });
    const result = (await response.json()) as { correct: boolean; score: number };
    expect(result.correct).toBe(true);
    expect(result.score).toBeGreaterThan(40);
  });

  it("serves the page for everything outside /api", async () => {
    const response = await call(makeEnv().env, "/");
    expect(await response.text()).toBe("page");
  });
});
