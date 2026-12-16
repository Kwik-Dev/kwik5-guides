---
title: クラウド
description: クレジット、キー、拒否の意味、およびエージェントのサーフェス
order: 3
audience: author, agent
status: partly available — two tools are decided, not built
updated: 2026-11-13
translation: machine
translated_model: gemma4:26b-mlx
source_hash: 6dee24a7f18c9246
translated_at: "2026-12-16"
---

# クラウド

クラウドには、ローカル環境では保証できない唯一の利点があります。それは、常に強力なGPUを利用でき、事前のインストールも一切不要であることです。プロジェクトの作成、ページの執筆、PSDの構築、アセットの確認、シミュレーターの実行といったその他の作業はすべて、無料かつローカル環境（D2）で行えます。

## クレジットとライセンスキー

|  |  |
| --- | --- |
| 1 credit | **$0.10** |
| 無料プラン | **30クレジット、お客様1人につき1回まで** (D16) — 本番環境のみ。以下のベータ版には含まれません。 |
| チャージ | 本番環境：公開後のクレジットページ。**現在、クラウドはベータ版です** — 以下をご参照ください |
| identity | クレジット購入時にPolarから発行される**ライセンスキー**です。アカウントやパスワードは必要ありません。キーそのものがクレジットを購入した証明であり、アイデンティティとなります。Polarのアカウントを作成する必要はなく、レンダリングのためにこのサイトにログインする必要もありません。 |

### クラウドはベータ版であり、キーは個人から発行されます。

本日は公開チェックアウトは行われていません。オペレーターが承認した際にキーが発行されるため、まずは**シート**をリクエストしてください。

- [beta access page](https://kwiksher.com/cloud-sandbox/beta-signup/) から**お問い合わせ**ください。CLIのリポジトリ（`Beta access`）では手動での対応が必要なステップについて、こちらで詳しく説明しています。
- 招待は**専用のエンドポイント**と共に届きます。ベータ版は別のWorkerおよびPolarのサンドボックスで動作するため、そのキーは本番環境用のキーではなく、両者が相互に検証されることはありません。
- ベータ版のシートは、Polarのテストカード `4242 4242 4242 4242` を使用して、**1回につき100クレジット**で購入できます。料金が発生することはありません。また、そこで作成したコンテンツが本番環境に存在することもありません。

キーを取得したら、招待状に記載されているエンドポイントに対してログインしてください。

```bash
kwik cloud login --endpoint https://kwik5-cloud-api-stage.kwiksher.workers.dev
```

ベータ版では、そのフラグは必須です。これがないと、クライアントは本番環境のWorkerと通信してしまいます。その場合、Workerはサンドボックスの組織を認識できないため、正しいライセンスキーであっても `401 that key is not a licence key` というエラーを返してしまいます。シェル全体に対して `KWIK_CLOUD_URL` を設定することも同様の効果がありますが、`--endpoint` なしで `kwik cloud login` を実行した場合は、現在保存されているエンドポイントがそのまま保持されます。

### ライセンスキーの入力

付与または購入されたクレジットとともにライセンスキーが発行されます。これは1行の文字列で、アカウントそのものを指します。別途登録の必要はありません。

**インタラクティブな通常の場合。** プロンプトはエコーバックされないため、ライセンスキーが画面上に表示されたり、シェルの履歴に残ったりすることはありません。

```bash
kwik cloud login
# Licence key:            ← paste, then Enter. Nothing is displayed while you paste.
```

**ファイルから、またはクリップボードから。** `--key-stdin` を使用すると、スクリプト内での実行や、すでにキーが保存されている場合に適した stdin からキーを読み取ることができます。

```bash
kwik cloud login --key-stdin < ~/Documents/kwik-licence-key.txt
pbpaste | kwik cloud login --key-stdin            # macOS: straight from the clipboard
```

その後、所要時間を確認してください。

```bash
kwik cloud status         # endpoint, key fingerprint, last job — exit 3 if not signed in
kwik cloud credits        # balance and the price list
kwik doctor               # signed in? which endpoint? (offline — it reads the stored config only)
```

What is printed back is a **fingerprint**, never the key. That is why there is no `kwik cloud login <key>` form: an argument lands in your shell history and in every process list on the machine, and a key in either of those is a key to rotate.

### 保存場所

すべてのプロジェクトの外部に、権限 **0600** で `cloud.json` ファイルを1つ作成します。これはディレクトリではなくファイルに対する設定です。`kwik` は `mkdir -p` でディレクトリを作成するため、この設定によってライセンスキーが適切に保護されます。

| OS | path |
| --- | --- |
| macOS | `~/Library/Application Support/kwik/cloud.json` |
| Linux | `~/.config/kwik/cloud.json` (or `$XDG_CONFIG_HOME/kwik/cloud.json`) |
| Windows | `~/.config/kwik/cloud.json` — 同様のルールが適用されます。`%AppData%` ブランチは存在しません。 |

`KWIK_HOME` を設定するとそのディレクトリが直接上書きされます。これは CI ジョブや別のプロファイルを使用したい場合に適しています。`kwik cloud login` は書き込まれたパスを表示し、`kwik cloud status` はエンドポイントとライセンスキーのフィンガープリントを表示します。これにより、「このマシンではどのキーを使用しているか？」という問いに対して、記憶に頼ることなくマシン自身から回答を得ることができます。

これは、プロジェクト内の `.kwik/` ディレクトリに保存されないよう意図的な設計になっています。そのディレクトリは Git の管理対象（`.kwik/project.json`）であるため、`git add -f` コマンド一つで認証情報がリポジトリにコミットされてしまうリスクを避けるためです。

### 置き換えとサインアウトを実行しています

```bash
kwik cloud login                 # writes the new key over the old one — atomic, old key not kept
kwik cloud status                # the fingerprint changes; that is how you confirm the swap
```

`kwik cloud logout` を実行すると、ファイルが空になり削除されるため、手動で削除した場合と同様に `kwik cloud status` は終了ステータス **3** で終了します。

```bash
kwik cloud logout                # the normal way
rm ~/.config/kwik/cloud.json     # the same thing by hand (Linux; see the table above)
```

### 安全に保つために

- **SSHのプライベートキーと同様に扱ってください。** これはクレジットを購入するためのものです。これを持っている人は誰でもクレジットを使用できます。
- **イシュー、チャット、ログ、またはスクリーンショットには決して貼り付けないでください。** `kwik` は、貼り付けの必要が一切なくなるよう、正確なフィンガープリントを出力します。
- **ファイルをバックアップやdotfileリポジトリの対象から除外してください** — Time Machine、`chezmoi`、`stow`、同期されたDocumentsフォルダなどが該当します。バックアップの中に認証情報が含まれているということは、他人のバックアップの中にその認証情報が含まれていることと同じです。
- 1台のデバイスごとに1つのライセンスキーが必要なわけではなく、1人につき1つのライセンスキーが必要となります。同じキーを使用して2台目のデバイスでログインすることは問題ありませんが、同僚とキーを共有することは禁止されています。
- **もし漏洩が発生した場合：** クレジットはすべて失われたものと想定してください。[クレジットのページ](https://kwiksher.com/cloud/credits/)から新しいライセンスキーを再発行し、その新しいキーを使用して `kwik cloud login` を実行してください。被害状況を確認するために `kwik cloud credits` を調べるのは、その後の手順です。まずキーを更新（ローテーション）することが、被害の拡大を防ぐ最善策です。
- **ファイルを直接コピーした場合は、必ずモードを確認してください：** `ls -l` の結果が `-rw-------` になっている必要があります。誰でも読み取れる状態のファイルにライセンスキーが含まれていると、すでにセキュリティが侵害されている可能性があります。`chmod 600` を実行した上で、キーを更新（ローテート）してください。

## Prices

機能一覧、ローカルとクラウドの比較、および価格については、[07 — What runs where](07-what-runs-where.md) をご覧ください。クラウド固有のルールは以下の通りです：

|  |  |
| --- | --- |
| unit | GPU秒ではなく、常に*ツール*の単位（画像数、開始からの経過時間、出力秒数、LoRAなど）を使用してください。 |
| rounding | **always up** — 部分的なユニットもフルユニットとして扱われます。これはすべての従量課金制サービスにおける仕組みであり、CLIが事前に表示する内容とも一致します。 |
| 無料プラン | お客様1人につき1回のみ30クレジットを提供（D16）。月額制ではなく、ライセンスキーごとの付与でもありません。 |
| failure | ジョブが失敗した場合、ホールドは解除されます。受け取っていないアーティファクトに対して料金が発生することはありません。 |
| settlement | 実際のユニット数 × 単価（**holdの範囲内に制限**） — ワーカーが見積もり以上の報告をした場合は見積もりのバグであり、追加請求ではありません。 |

## 拒否された場合の表示例

拒否は**決定事項であり、再試行すべきエラーではありません**。

```json
{ "error": "insufficient_credits",
  "message": "This job needs 2 credits; 0 available.",
  "credits_available": 0, "estimated_cost": 2,
  "top_up_url": "https://kwiksher.com/cloud/credits/", "retry_after": 0 }
```

HTTP `402` が返されます。`403` や `500` は返されません。MCP経由では、同じボディが `isError: true` を伴う **tool result** として、HTTP 200 で届きます。これは、MCPにおいて「ツールは実行されたが、拒否された」という状態をこのように定義しているためです。

| status | meaning | 使いかた |
| --- | --- | --- |
| `400` | 不正なリクエスト — `Idempotency-Key` が不足しています、不明なツールです、単位が正しくありません、または期間の上限を超えています | リクエストを修正しました。料金は発生していません。 |
| `401` | ライセンスキーが見つからないか、無効です | `kwik cloud login` |
| `402` | クレジットが不足しています | `estimated_cost` と `top_up_url` を読み取ります。ループは行いません。 |
| `404` | 不明なジョブ（または他の顧客に属するジョブ） | IDを確認してください |
| `409` | 同じ `Idempotency-Key` で、異なるボディ | 別の作業には新しいキーを使用してください |
| `503` | GPUの容量が不足しているか、そのツールにワーカーがまだ割り当てられていません。 | `retry_after` の経過後に再試行してください。**待機状態はすでに解除されています。** |

## Idempotency

すべてのリクエスト送信には `Idempotency-Key` が必要です。同じキーで同じボディを送信した場合、**同じジョブが返され、料金は発生しません**。これにより、リトライを安全に行うことができます。同じキーを使用しながらボディが異なる場合は、異なる作業として扱われるため、サイレントなリプレイではなく `409` エラーが返されます。

Over MCP you never type a key: it is derived as `mcp:<sha256(name + arguments)>`, so a retried identical call replays the same job instead of paying twice.

## ジョブの状態

```
reserved ──► queued ──► running ──► settled
    │           │           │
    └───────────┴───────────┴────► failed   (hold released, nothing charged)
```

ホールド（保留）状態は、実際のクレジットとしてカウントされます。これは、キューへの追加に失敗した場合やジョブが失敗した場合、あるいはAPIが実行中に停止した際に、リコンサイラーによって解放されます。リコンサイラーは10分ごとに実行されるクローンジョブであり、20分以上キューに残っているジョブをキャンセルします。**ランナーが「実行中」と報告しているジョブについては、このタイムアウトによってキャンセルされることはありません**。そのジョブは、ランナー自身の実行制限によって管理されます。

## エージェント：MCPとスキルファイル

|  |  |
| --- | --- |
| endpoint | `POST https://kwik5-cloud-api.kwiksher.workers.dev/mcp` (JSON-RPC: `initialize`, `tools/list`, `tools/call`) — the Worker's own hostname; there is no `api.kwiksher.com` record |
| auth | ベアラートークンとしてのライセンスキー |
| discovery | `GET /v1/tools.json` — マシン読み取り用; `GET /v1/skill` — エージェントが読み取るMarkdown形式 |
| ローカルファサード | **設計段階であり、実装は未完了です** — stdio経由の`kwik mcp`は、クラウドツールをリストアップしてプロキシするため、エージェントは単一のツールボックスとして認識でき、どのツールが有料であるかを個別に知る必要がなくなります。現在のCLIには`mcp`コマンドは存在しません。[10 — Agents](10-agents.md)に現在のステータスが記載されており、代わりに`kwik skill`ファイルが存在しています。 |

両方のディスカバリードキュメントは**単一のカタログから生成される**ため、存在しないツールについて記述することはできません。ワーカーがデプロイされていないツールについては、`500`エラーではなく、ホールドを解除した状態で`tool_unavailable`を返すべきです。これが現在判明している欠陥です。現時点ではこのエラーはスローされないため、サポートされていないツールであっても、レンダリングエンドポイントにキューに入れられてしまいます。

## クラウドに決して届かないもの

書き出されるのは、シーン、キャストの登録情報、サイズ、そして出力キーまたは事前署名済みの送信先のみです。原稿やブックツリー、顧客キーが書き出されることはありません。ログには `job_id`、ユニット、タイミング、ハッシュが含まれますが、**プロンプト、キャプション、OCRテキストは一切含まれません**（§6参照）。オブジェクトは30日で期限切れとなり、アップロードされたソースは24時間で削除されます。Cast LoRAsはアカウントが有効な間保持され、リクエストがあれば24時間以内に削除されます。お客様のアートが学習に使用されることは一切ありません。
