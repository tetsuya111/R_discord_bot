"""Discord Bot - 指定チャンネルにメッセージを送信する

Usage:
  discord_bot.py <channel> <message>
  discord_bot.py -h | --help

Arguments:
  <channel>   チャンネル名（部分一致）
  <message>   送信するテキスト、またはテキストファイルのパス

Options:
  -h --help   ヘルプを表示する
"""

import asyncio
import logging
import os
import sys
from datetime import datetime
from pathlib import Path

import discord
from docopt import docopt
from dotenv import load_dotenv


def setup_logging() -> logging.Logger:
    logs_dir = Path("logs")
    logs_dir.mkdir(exist_ok=True)

    log_file = logs_dir / f"{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(message)s",
        handlers=[
            logging.FileHandler(log_file, encoding="utf-8"),
            logging.StreamHandler(sys.stdout),
        ],
    )
    return logging.getLogger(__name__)


async def send_discord_message(
    token: str,
    guild_id: int,
    channel_name: str,
    message: str,
    logger: logging.Logger,
) -> None:
    intents = discord.Intents.default()
    client = discord.Client(intents=intents)

    @client.event
    async def on_ready() -> None:
        logger.info(f"ログイン成功: {client.user}")
        logger.info(f"参加済みサーバー: {[(g.id, g.name) for g in client.guilds]}")

        guild = client.get_guild(guild_id)
        if guild is None:
            logger.error(f"サーバーが見つかりません: {guild_id}")
            await client.close()
            return

        logger.info(f"サーバー: {guild.name}")

        matched = [
            ch for ch in guild.text_channels
            if channel_name.lower() in ch.name.lower()
        ]

        if not matched:
            logger.error(f"チャンネルが見つかりません: '{channel_name}'")
            await client.close()
            return

        channel = matched[0]
        if len(matched) > 1:
            names = ", ".join(f"#{c.name}" for c in matched)
            logger.warning(f"複数チャンネルが一致しました ({names})。最初の #{channel.name} を使用します")

        logger.info(f"送信先チャンネル: #{channel.name} (id={channel.id})")

        await channel.send(message)
        logger.info("メッセージ送信完了")

        await client.close()

    await client.start(token)


def main() -> None:
    args = docopt(__doc__)
    logger = setup_logging()

    load_dotenv()

    token = os.getenv("DISCORD_TOKEN")
    server_id_str = os.getenv("DISCORD_SERVER_ID")

    if not token:
        logger.error(".env に DISCORD_TOKEN が設定されていません")
        sys.exit(1)
    if not server_id_str:
        logger.error(".env に DISCORD_SERVER_ID が設定されていません")
        sys.exit(1)

    try:
        guild_id = int(server_id_str)
    except ValueError:
        logger.error(f"DISCORD_SERVER_ID が数値ではありません: {server_id_str}")
        sys.exit(1)

    channel_name: str = args["<channel>"]
    message_arg: str = args["<message>"]

    message_path = Path(message_arg)
    if message_path.is_file():
        logger.info(f"ファイルからメッセージを読み込みます: {message_path}")
        message = message_path.read_text(encoding="utf-8")
    else:
        message = message_arg

    preview = message[:50] + "..." if len(message) > 50 else message
    logger.info(f"チャンネル名: {channel_name}")
    logger.info(f"メッセージ: {preview}")

    asyncio.run(
        send_discord_message(
            token=token,
            guild_id=guild_id,
            channel_name=channel_name,
            message=message,
            logger=logger,
        )
    )


if __name__ == "__main__":
    main()
