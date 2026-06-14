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

import logging
import os
import sys
from datetime import datetime
from pathlib import Path

import requests
from docopt import docopt
from dotenv import load_dotenv

DISCORD_API = "https://discord.com/api/v10"


def setup_logging() -> logging.Logger:
    logs_dir = Path(__file__).parent / "logs"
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


def send_discord_message(
    token: str,
    guild_id: int,
    channel_name: str,
    message: str,
    logger: logging.Logger,
) -> None:
    headers = {
        "Authorization": f"Bot {token}",
        "Content-Type": "application/json",
    }

    resp = requests.get(f"{DISCORD_API}/guilds/{guild_id}/channels", headers=headers)
    resp.raise_for_status()

    text_channels = [ch for ch in resp.json() if ch["type"] == 0]
    matched = [ch for ch in text_channels if channel_name.lower() in ch["name"].lower()]

    if not matched:
        logger.error(f"チャンネルが見つかりません: '{channel_name}'")
        sys.exit(1)

    channel = matched[0]
    if len(matched) > 1:
        names = ", ".join(f"#{c['name']}" for c in matched)
        logger.warning(f"複数チャンネルが一致しました ({names})。最初の #{channel['name']} を使用します")

    logger.info(f"送信先チャンネル: #{channel['name']} (id={channel['id']})")

    resp = requests.post(
        f"{DISCORD_API}/channels/{channel['id']}/messages",
        headers=headers,
        json={"content": message},
    )
    resp.raise_for_status()
    logger.info("メッセージ送信完了")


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

    send_discord_message(
        token=token,
        guild_id=guild_id,
        channel_name=channel_name,
        message=message,
        logger=logger,
    )


if __name__ == "__main__":
    main()
