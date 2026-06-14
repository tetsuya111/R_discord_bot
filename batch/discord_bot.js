#!/usr/bin/env node
/**
 * Discord Bot - 指定チャンネルにメッセージを送信する
 *
 * Usage:
 *   node discord_bot.js <channel> <message>
 *
 * Arguments:
 *   <channel>   チャンネル名（部分一致）
 *   <message>   送信するテキスト、またはテキストファイルのパス
 */

"use strict";

const fs = require("fs");
const path = require("path");

const DISCORD_API = "https://discord.com/api/v10";
const SCRIPT_DIR = __dirname;

// ── logging ───────────────────────────────────────────────────────────────────

function pad(n) {
  return String(n).padStart(2, "0");
}

function timestampStr(date) {
  return (
    `${date.getFullYear()}${pad(date.getMonth() + 1)}${pad(date.getDate())}` +
    `_${pad(date.getHours())}${pad(date.getMinutes())}${pad(date.getSeconds())}`
  );
}

function isoStr(date) {
  return (
    `${date.getFullYear()}-${pad(date.getMonth() + 1)}-${pad(date.getDate())} ` +
    `${pad(date.getHours())}:${pad(date.getMinutes())}:${pad(date.getSeconds())},` +
    `${String(date.getMilliseconds()).padStart(3, "0")}`
  );
}

function setupLogger() {
  const logsDir = path.join(SCRIPT_DIR, "logs");
  fs.mkdirSync(logsDir, { recursive: true });

  const logFile = path.join(logsDir, `${timestampStr(new Date())}.log`);
  const stream = fs.createWriteStream(logFile, { encoding: "utf8" });

  function write(level, message) {
    const line = `${isoStr(new Date())} [${level}] ${message}`;
    process.stdout.write(line + "\n");
    stream.write(line + "\n");
  }

  return {
    info: (msg) => write("INFO", msg),
    warning: (msg) => write("WARNING", msg),
    error: (msg) => write("ERROR", msg),
  };
}

// ── .env parser ───────────────────────────────────────────────────────────────

function loadEnv(envPath) {
  if (!fs.existsSync(envPath)) return;
  for (const line of fs.readFileSync(envPath, "utf8").split("\n")) {
    const trimmed = line.trim();
    if (!trimmed || trimmed.startsWith("#")) continue;
    const eq = trimmed.indexOf("=");
    if (eq === -1) continue;
    const key = trimmed.slice(0, eq).trim();
    const val = trimmed.slice(eq + 1).trim().replace(/^["']|["']$/g, "");
    if (!(key in process.env)) process.env[key] = val;
  }
}

// ── Discord REST API ──────────────────────────────────────────────────────────

async function getChannels(guildId, headers) {
  const res = await fetch(`${DISCORD_API}/guilds/${guildId}/channels`, { headers });
  if (!res.ok) {
    throw new Error(`チャンネル一覧の取得に失敗しました: ${res.status} ${res.statusText}`);
  }
  return res.json();
}

async function postMessage(channelId, content, headers) {
  const res = await fetch(`${DISCORD_API}/channels/${channelId}/messages`, {
    method: "POST",
    headers,
    body: JSON.stringify({ content }),
  });
  if (!res.ok) {
    throw new Error(`メッセージ送信に失敗しました: ${res.status} ${res.statusText}`);
  }
}

async function sendDiscordMessage(token, guildId, channelName, message, logger) {
  const headers = {
    Authorization: `Bot ${token}`,
    "Content-Type": "application/json",
  };

  const channels = await getChannels(guildId, headers);
  const matched = channels
    .filter((ch) => ch.type === 0)
    .filter((ch) => ch.name.toLowerCase().includes(channelName.toLowerCase()));

  if (matched.length === 0) {
    logger.error(`チャンネルが見つかりません: '${channelName}'`);
    process.exit(1);
  }

  const channel = matched[0];
  if (matched.length > 1) {
    const names = matched.map((c) => `#${c.name}`).join(", ");
    logger.warning(
      `複数チャンネルが一致しました (${names})。最初の #${channel.name} を使用します`
    );
  }

  logger.info(`送信先チャンネル: #${channel.name} (id=${channel.id})`);
  await postMessage(channel.id, message, headers);
  logger.info("メッセージ送信完了");
}

// ── main ──────────────────────────────────────────────────────────────────────

async function main() {
  const args = process.argv.slice(2);

  if (args.includes("-h") || args.includes("--help")) {
    process.stdout.write(
      "Usage: node discord_bot.js <channel> <message>\n\n" +
        "Arguments:\n" +
        "  <channel>   チャンネル名（部分一致）\n" +
        "  <message>   送信するテキスト、またはテキストファイルのパス\n"
    );
    process.exit(0);
  }

  if (args.length < 2) {
    process.stderr.write("Usage: node discord_bot.js <channel> <message>\n");
    process.exit(1);
  }

  const logger = setupLogger();

  loadEnv(path.resolve(SCRIPT_DIR, "../.env"));

  const token = process.env.DISCORD_TOKEN;
  const serverIdStr = process.env.DISCORD_SERVER_ID;

  if (!token) {
    logger.error(".env に DISCORD_TOKEN が設定されていません");
    process.exit(1);
  }
  if (!serverIdStr) {
    logger.error(".env に DISCORD_SERVER_ID が設定されていません");
    process.exit(1);
  }

  const [channelName, messageArg] = args;

  let message;
  if (fs.existsSync(messageArg)) {
    logger.info(`ファイルからメッセージを読み込みます: ${messageArg}`);
    message = fs.readFileSync(messageArg, "utf8");
  } else {
    message = messageArg;
  }

  const preview = message.length > 50 ? message.slice(0, 50) + "..." : message;
  logger.info(`チャンネル名: ${channelName}`);
  logger.info(`メッセージ: ${preview}`);

  await sendDiscordMessage(token, serverIdStr.trim(), channelName, message, logger);
}

main().catch((err) => {
  process.stderr.write(`エラー: ${err.message}\n`);
  process.exit(1);
});
