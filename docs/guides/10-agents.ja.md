---
title: "エージェント：スキルファイル、およびMCPなし"
description: 現在のKwikでAIエージェントが取得できるもの：MCPサーバーを介さず、SKILL.mdとJSON出力がセットで提供されます。その実例としてpiが示されており、さらにツールチェーンがエージェントに対して「決して回答してはならない」と要求する事項についても説明しています。
order: 10
audience: agent, author
updated: 2026-12-03
translation: machine
translated_model: gemma4:26b-mlx
source_hash: c0796ddcb42a3a04
translated_at: "2026-12-16"
---

エージェントは、あなたと同じ方法で `kwik` を操作します。つまり、バイナリを実行するだけです。デーモンも、ソケットも、プラグインAPIも存在しません。エージェントがターミナルから得られるのは、**スキルファイル**、ほとんどのコマンドにおける **`--json`** オプション、そして**それぞれが特定の意味を持つ終了コード**のみです。また、エージェントが利用できないものとして、MCPサーバーも挙げられます。これは明確に伝えておくべき点です。「Kwik CloudにはMCPエンドポイントがある」のは事実ですが、「`kwik` はMCPサーバーである」わけではないからです。

| what | status |
| --- | --- |
| `kwik skill print` / `install` / `update` | **利用可能** — このページを書き出すには、CLI自体のバイナリに対して実行してください |
| プロジェクトテンプレート独自のスキルである `kwik-book-builder` | **利用可能** — `kwik new` を実行するとプロジェクトと共にクローンされます。エージェントが参照する場所に配置するには、`cp` コマンドを使用します。 |
| `kwik mcp` — クラウドツールをstdio経由で利用するためのファサード | **設計はされていますが、実装はされていません** — CLIには `mcp` コマンドが存在しません |
| クラウドのWorker上での `POST /mcp` | `kwik` のものではなく、API 自体のエンドポイント ([03 — The cloud](03-cloud.md)) を使用します。CLI を介したプロキシ処理は行われません。 |
| ローカルバックエンド用のMCPサーバー | **利用可能です。これはGuaardvarkのものです** — `kwik` コマンドではなく、`127.0.0.1:8788/mcp` で `python -m backend.mcp http` を実行してください |

## `kwik skill` — 3つのサブコマンド

```
kwik skill print                       # the bundled SKILL.md, to stdout
kwik skill install [--for AGENT] [--dir PATH] [--json]
kwik skill update  [--force] [--json]  # compare with GET /v1/skill, then write
```

| `--for` | 書き込み先のディレクトリ |
| --- | --- |
| `claude` (default) | `~/.claude/skills/kwik5/` |
| `codex` | `~/.codex/skills/kwik5/` |
| `pi` | `~/.pi/agent/skills/kwik5/` |
| `cursor` | `~/.cursor/rules/kwik5/` |

`--dir PATH` はテーブルの内容を完全に上書きします。これはプロジェクトローカルのスキルディレクトリやテスト環境で求められる動作です。`install` は1つではなく、**2つ**のファイルを書き込みます。

| file | 概要 |
| --- | --- |
| `SKILL.md` | エージェントが読み取るMarkdownの内容：コストの発生条件、ジョブの形式、拒否が意味すること、エンドツーエンドの例、およびルールについて |
| `tools.json` | 同一のクラウドカタログをマシンリーダブルな形式で提供します。これにより、呼び出しの価格設定や差分比較を行いたいエージェントが、自然言語を解析する必要がなくなります。 |

どちらも**バイナリに同梱されている**ため、ネットワーク接続やライセンスキーなしで `install` を実行できます。一方、`update` はその逆の動作をします。設定されたエンドポイントから `GET /v1/skill` を取得し（認証なしの読み取りが許可されている公開ドキュメントです）、比較を行います。既存の編集内容を上書きすることはありません。

| exit | meaning |
| --- | --- |
| **0** | 記述済み、または既に同一の状態 |
| **3** | インストールされているコピーはサービス上のものとは異なり、ローカルでの編集が含まれています。内容を確認してから `--force` を実行してください。 |
| **4** | エンドポイントに接続できませんでした。同梱されているコピーは引き続き動作します。 |
| **5** | `GET /v1/skill` が 200 以外のステータスコードを返しました |
| **10** | バンドルされたリソースがバイナリ内に存在しません。これはマシン（ハードウェア）の問題ではなく、ビルドの問題です。 |

2つのコピーが意図的に保持されています。同梱されているものは*お客様のバイナリ*のバージョンと一致し、配信されているものは*デプロイされたAPI*のバージョンと一致します。`--json` を実行すると、書き込みを行うことなく両方の比較結果がレポートされます。

## pi: コマンドを1つ実行し、その後英語で質問してください

```bash
kwik skill install --for pi --json
# {"dir":"/Users/you/.pi/agent/skills/kwik5",
#  "installed":"/Users/you/.pi/agent/skills/kwik5/SKILL.md","source":"bundled"}
```

piは起動時にスキルディレクトリ（`~/.pi/agent/skills/`、`~/.agents/skills/`、およびプロジェクトの`.agents/skills/`）をスキャンし、各スキルの名前と説明をモデルに伝えます。スキルの本体は、タスクがその説明と一致したときにのみ読み込まれるため、切り替えの操作は不要です。**セッションを再起動**するだけで、次回のレンダリング、クレジット、またはビデオクリップに関するリクエストが届くときには、すでに契約（コントラクト）が準備された状態になっています。

```text
> what will a page render cost, and can I retry it if the network drops?
  → 2 credits for cast_render; the submit needs an Idempotency-Key, and a retry
    with the same key returns the same job and costs nothing.
```

```text
> render page p3 of my-book — Ellie in the meadow
  kwik book set my-book p3 --tags ellie,meadow --action "@ellie walks through @meadow."
  kwik cloud render --scene .kwik/scenes/my-book/p3.json --book my-book --page p3
  kwik cloud wait <job_id> --download .kwik/out
```

2つ目のものはループ全体を表しています。エージェントが支出前に価格を設定し、リトライせずに402で停止する理由は、このスキルにあります。

**ユーザー単位ではなくプロジェクト単位で:** `kwik skill install --for pi --dir .agents/skills/kwik5` — pi はプロジェクトの `.agents/skills/` も読み込むため、スキルがリポジトリと共に管理され、二度インストールする手間が省けます。

## Claude Code: 同一ファイル、独自のディレクトリ

```bash
kwik skill install --for claude --json
# {"dir":"/Users/you/.claude/skills/kwik5",
#  "installed":"/Users/you/.claude/skills/kwik5/SKILL.md","source":"bundled"}
```

Claude Codeは、個人のスキルを`~/.claude/skills/`から、プロジェクトのスキルを`.claude/skills/`から読み取ります。これはpiインストール版との唯一の違いです。どちらも`SKILL.md`と`tools.json`を取得し、同じ説明によってルーティングされます。プロジェクトローカルのコピーを作成するには：

```bash
cd my-book
kwik skill install --for claude --dir .claude/skills/kwik5
claude
> narrate page p3 from its caption, and tell me the cost before you start
```

問題が発生した際に重要となる2つのフラグがあります。`--dir PATH` を使用するとテーブルが完全に上書きされます。また、`kwik skill install` は何度実行しても安全です。このコマンドは `SKILL.md` と `tools.json` を上書きしますが、それ以外のディレクトリ内のファイルには一切影響を与えません。

## このテンプレートにはスキルも含まれています。

`kwik new` は `kwik-book-builder` というプロジェクトルートに独自の `SKILL.md` を持つ `kwik5-project-template` をクローンします。このドキュメントは請求に関するものではなく、制作に関するものです。そこには、4種類のブックバリアント、ページ構成（1920 × 1280 のページ、1280 × 720 のビデオ、クロマ `#00B140`）、`kwik script run` パイプライン、作業時間を浪費させる落とし穴、そして「完了」の定義について記載されています。エージェントはリポジトリのルートをスキャンしないため、お使いのエージェントが参照する場所に配置してください。

```bash
mkdir -p .agents/skills/kwik5-book-builder
cp SKILL.md .agents/skills/kwik5-book-builder/          # pi; use .claude/skills/… for Claude Code
```

2つのスキル、2つの役割：`kwik5`は「コストはいくらか、どうすればクレジットを無駄にせずに済むか」という問いに答え、`kwik5-book-builder`は「このページはどのバリアントか、なぜ空白なのか」という問いに答えます。

## スキルがエージェントに実際に伝える内容

コマンドリファレンスではありません。これらがないと、エージェントが陥りやすい4つの問題点について説明します。

- 各ツールの**利用料金**は以下の通りです。なお、ローカルでの作業は無料です。`cast_render` は画像1枚につき2クレジット、`tts_speak` と `music_bed` は開始1分につき1クレジット、`video_clip` は1秒につき5クレジット、`cast_train` は40クレジットです。10ページのブックの場合、合計は約290クレジットとなります。
- **送信時には `Idempotency-Key` が必須です** — 同じキーを使用してリトライしても、同じジョブが返されるだけで追加料金は発生しません。この仕組みにより、ネットワークエラーが発生してもエージェントは安全にリトライを行うことができます。
- **402はエラーではなく、一つの意思決定です**：`credits_available` と `top_up_url` を読み取って処理を停止してください。MCP経由では、同じボディが `isError: true` かつ HTTP 200 としてツール結果として返されるため、ステータスコードのみを読み取るエージェントでは無限ループに陥る可能性があります。
- **ループの仕組み** — `kwik new`、`kwik book set`、`kwik cloud render`、`kwik cloud wait --download`、`kwik asset check`、`kwik run` — および、ライセンスキーをコマンドラインに入力しないというルール。`kwik cloud login` を使用して、権限 `0600` でプロンプトを表示し、保存します。

## ツールチェーンは、エージェントがユーザーに代わって回答すべきではない唯一の領域です。

`kwik` コマンドのほとんどは、フラグを指定して実行し、そのまま終了します。一方、`kwik setup` は**対話形式の質問**を行い、その回答に基づいて venv へのソフトウェアのインストールやパッケージマネージャーの実行を行います。エージェントがこのようなメニュー待ちの状態になることがあってはなりません。

| エージェントの動作は | not |
| --- | --- |
| `kwik setup --tools=print` — すべてのインストールコマンドを実行しましたが、何も実行されません | メニューに回答を流し込みます |
| `kwik setup --json` — ドキュメントと同様の設定を行います | `--native` はバックエンドの処理を行うものと推測されます（現在は無視されます）。 |
| `KWIK_NO_DOWNLOADS=1` (または `--tools=skip`) を指定すると、制限された環境下でもダウンロードをスキップできます。 | root権限を必要とするコマンド（`apt`、`dnf`、`pacman`など）を実行しました |
| `kwik doctor --json` を実行すると、実際にマシンにインストールされているツールが `tools[]` に表示されます。 | treat a present-but-wrong tool as present (a theora-less ffmpeg is `wrong`) |
| 印刷されたブロックを人間に渡します | 終了コード 8 で失敗したインストールを再試行してください |

EOFにおける`stdin`は、処理が停止するのではなくスキップされるため、ヘッドレス環境での`kwik setup`は安全に終了します。出力されるブロックはインターフェースであり、「これを実行してください。その後、`kwik doctor`で確認できます」と報告するエージェントは、正しく機能しています。プローブ、プラン、および終了コードについては、リファレンスマニュアルの[The toolchain kwik setup asks about](https://kwiksher.com/cloud-sandbox/reference/oss/toolchain/)に記載されています。

## MCPのストーリーが実際に保存されている場所

`kwik` コマンドではない3つのサーフェス：

| surface | その役割 | エージェントへの到達方法 |
| --- | --- | --- |
| クラウドワーカー | JSON-RPC経由で利用可能な4つの有料ツール（`initialize`、`tools/list`、`tools/call`） | `POST https://kwik5-cloud-api.kwiksher.workers.dev/mcp`, licence key as bearer — see [03 — The cloud](03-cloud.md) |
| クラウドワーカー、ディスカバリー | ドキュメントとしてのカタログとスキル | `GET /v1/tools.json` および `GET /v1/skill` を、Markdownを解析するのではなく、同梱されているコピーと比較して差分を確認するように変更します |
| Guaardvark | ローカルバックエンド：生成ジョブ、モデル、メディアパイプライン | 独自のサーバー、`python -m backend.mcp http` → `127.0.0.1:8788/mcp`。プロジェクトのドキュメントに記載されています。 |

ローカルのMCPが実際に生成する画像やクリップ、およびそれらの保存先については、[11 — Assets](11-assets.md) をご確認ください。

`kwik mcp` は、クラウドツールを一つの stdio ツールボックスとして扱うように設計されています（これにより、エージェントはどのツールが有料であるかを意識する必要がありません）。現在はまだ**構築中**です。構築が完了するまでの間、クラウド経由の呼び出しを行うエージェントはライセンスキーを使用して Worker に直接接続し、ローカルでの生成を行うエージェントは Guaardvark の MCP に接続します。`kwik` は、その間を仲介する bash によって制御されるパイプラインです。
