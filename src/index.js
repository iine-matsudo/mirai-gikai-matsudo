// みらい議会＠松戸市 Worker
// 静的資産は assets 設定で配信し、ここでは /api/chat だけを処理する。
// チャット: Gemini（無料枠）を主、Workers AI を従とするフォールバック。
// どちらも上限なら復活時刻つきメッセージを返す。課金は有効化しない前提。

const LIMIT_MESSAGE =
  "本日のAIチャットは上限に達しました。Cloudflare分は朝9時、Gemini分は17時（夏は16時）に復活します。議案の解説はそのまま読めます。";

function json(data, status = 200) {
  return new Response(JSON.stringify(data), {
    status,
    headers: { "content-type": "application/json; charset=utf-8" },
  });
}

function buildPrompt(bill, question, mode) {
  return [
    "あなたは松戸市議会の議案を市民に説明する案内役です。",
    "次の議案情報だけを根拠に答えてください。書かれていないことは「議案情報からは分かりません」と答えてください。",
    "政治的な賛否や評価は述べないでください。回答は日本語で、3文以内にしてください。",
    ...(mode === "easy"
      ? ["読み手は小学校高学年です。難しい漢字や専門用語を避け、短い文で、小学校高学年でも分かる言葉で答えてください。"]
      : []),
    "",
    `議案第${bill.no}号「${bill.title}」`,
    `やさしい解説: ${bill.easy}`,
    `くわしい解説: ${bill.detail}`,
    "",
    `質問: ${question}`,
  ].join("\n");
}

async function askGemini(env, prompt) {
  const model = env.GEMINI_MODEL || "gemini-2.5-flash-lite";
  const res = await fetch(
    `https://generativelanguage.googleapis.com/v1beta/models/${model}:generateContent`,
    {
      method: "POST",
      headers: {
        "content-type": "application/json",
        "x-goog-api-key": env.GEMINI_API_KEY,
      },
      body: JSON.stringify({
        contents: [{ parts: [{ text: prompt }] }],
        generationConfig: { maxOutputTokens: 400 },
      }),
    },
  );
  if (!res.ok) throw new Error(`gemini ${res.status}`);
  const data = await res.json();
  const text = data?.candidates?.[0]?.content?.parts?.map((p) => p.text).join("");
  if (!text) throw new Error("gemini empty");
  return text;
}

async function askWorkersAI(env, prompt) {
  const model = env.WORKERS_AI_MODEL || "@cf/meta/llama-3.1-8b-instruct-fp8-fast";
  const result = await env.AI.run(model, {
    messages: [{ role: "user", content: prompt }],
    max_tokens: 400,
  });
  const text = result?.response;
  if (!text) throw new Error("workers-ai empty");
  return text;
}

async function handleChat(request, env) {
  let body;
  try {
    body = await request.json();
  } catch {
    return json({ error: "bad request" }, 400);
  }
  const bill = body?.bill;
  const question = String(body?.question || "").slice(0, 500).trim();
  if (!bill || !question) return json({ error: "bill and question required" }, 400);

  const prompt = buildPrompt(bill, question, body?.mode === "easy" ? "easy" : "detail");

  // よくある質問のキャッシュ（KVバインディングがある場合のみ）
  const cacheKey = env.CHAT_CACHE
    ? `chat:${bill.no}:${question}`
    : null;
  if (cacheKey) {
    const hit = await env.CHAT_CACHE.get(cacheKey);
    if (hit) return json({ answer: hit, source: "cache" });
  }

  let answer = null;
  let source = null;
  if (env.GEMINI_API_KEY) {
    try {
      answer = await askGemini(env, prompt);
      source = "gemini";
    } catch {
      // 上限・障害時は Workers AI へフォールバック
    }
  }
  if (!answer && env.AI) {
    try {
      answer = await askWorkersAI(env, prompt);
      source = "workers-ai";
    } catch {
      // 両方だめなら上限メッセージ
    }
  }
  if (!answer) return json({ answer: LIMIT_MESSAGE, source: "limit" });

  if (cacheKey) {
    // 質問文は保存しない方針のため、個人情報を含みうる長い質問はキャッシュしない
    if (question.length <= 60) {
      await env.CHAT_CACHE.put(cacheKey, answer, { expirationTtl: 60 * 60 * 24 * 30 });
    }
  }
  return json({ answer, source });
}

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    if (url.pathname === "/api/chat" && request.method === "POST") {
      return handleChat(request, env);
    }
    if (url.pathname === "/api/health") {
      return json({ ok: true });
    }
    // それ以外は静的資産へ
    return env.ASSETS.fetch(request);
  },
};
