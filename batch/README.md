# batch

Discord の指定チャンネルにメッセージを送信するバッチスクリプト群。

## ファイル構成

```
batch/
├── discord_bot.py   # チャンネル指定メッセージ送信スクリプト
└── logs/            # 実行ログ（自動生成）
```

## セットアップ

### 1. 依存パッケージのインストール

```bash
pip install -r requirements.txt
```

### 2. `.env` の設定

プロジェクトルートの `.env` に BOT 情報を記載する（`.env.sample` を参考に作成）。

```env
DISCORD_TOKEN=your_bot_token_here
DISCORD_SERVER_ID=your_server_id_here
```

| キー | 説明 |
|------|------|
| `DISCORD_TOKEN` | Discord Developer Portal で取得した BOT トークン |
| `DISCORD_SERVER_ID` | 送信先サーバー（ギルド）の ID |

> **サーバー ID の確認方法**: Discord でサーバー名を右クリック →「ID をコピー」（開発者モードが必要）

## 使い方

プロジェクトルートまたは `batch/` ディレクトリから実行する。

```bash
# プロジェクトルートから
python batch/discord_bot.py <channel> <message>

# batch/ ディレクトリから
python discord_bot.py <channel> <message>
```

### 引数

| 引数 | 説明 |
|------|------|
| `<channel>` | 送信先チャンネル名（部分一致） |
| `<message>` | 送信するテキスト、またはテキストファイルのパス |

### 実行例

```bash
# テキストを直接送信
python batch/discord_bot.py general "こんにちは！"

# テキストファイルの内容を送信
python batch/discord_bot.py general batch/test.txt
```

複数チャンネルが部分一致した場合は先頭のチャンネルを使用し、警告ログを出力する。

## ログ

実行ログは `batch/logs/YYYYMMDD_HHMMSS.log` に保存される。
