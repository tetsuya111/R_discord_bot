# batch

Discord の指定チャンネルにメッセージを送信するバッチスクリプト群。

## ファイル構成

```
batch/
├── discord_bot.py   # チャンネル指定メッセージ送信スクリプト（Python）
├── discord_bot.js   # チャンネル指定メッセージ送信スクリプト（Node.js）
└── logs/            # 実行ログ（自動生成）
```

## 共通設定

### `.env` の設定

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

---

## Python 版 (`discord_bot.py`)

### セットアップ

```bash
pip install -r requirements.txt
```

### 使い方

```bash
# プロジェクトルートから
python batch/discord_bot.py <channel> <message>

# batch/ ディレクトリから
python discord_bot.py <channel> <message>
```

### 実行例

```bash
# テキストを直接送信
python batch/discord_bot.py general "こんにちは！"

# テキストファイルの内容を送信
python batch/discord_bot.py general batch/test.txt
```

---

## Node.js 版 (`discord_bot.js`)

**Node.js 18 以上**が必要（外部 npm パッケージ不要、`fetch` はビルトインを使用）。

### 使い方

```bash
# プロジェクトルートから
node batch/discord_bot.js <channel> <message>

# batch/ ディレクトリから
node discord_bot.js <channel> <message>
```

### 実行例

```bash
# テキストを直接送信
node batch/discord_bot.js general "こんにちは！"

# テキストファイルの内容を送信
node batch/discord_bot.js general batch/test.txt
```

---

## 引数

| 引数 | 説明 |
|------|------|
| `<channel>` | 送信先チャンネル名（部分一致） |
| `<message>` | 送信するテキスト、またはテキストファイルのパス |

複数チャンネルが部分一致した場合は先頭のチャンネルを使用し、警告ログを出力する。

## 処理フロー

1. `.env` から `DISCORD_TOKEN` と `DISCORD_SERVER_ID` を読み込む
2. Discord REST API (`GET /guilds/{id}/channels`) でチャンネル一覧を取得
3. テキストチャンネル（type=0）の中から `<channel>` で部分一致検索
4. 一致したチャンネルへ `POST /channels/{id}/messages` でメッセージを送信
5. 実行結果をログファイルと標準出力に出力

## ログ

実行ログは `batch/logs/YYYYMMDD_HHMMSS.log` に保存される（スクリプトの場所を基準に自動生成）。
