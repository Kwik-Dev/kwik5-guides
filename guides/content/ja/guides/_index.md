---
title: ガイド
description: まずは、セットアップ、Fountainスクリプト、生成された画像、そしてSimulatorという、絵本を完成させるまでの最短ルートをご紹介します。各ステップの詳細な仕様については、その後に解説します。
translation: machine
translated_model: gemma4:26b-mlx
source_hash: e4333030453ba735
translated_at: "2026-12-16"
---

<!-- Mirrors the "Start here" section of docs/guides/README.md; keep the two in step. -->

## まずはここから — 6つのショットでブックを作成しましょう

以下はすべてリファレンスです。これは最短のパスであり、**エージェントは6つのショットすべてを実行できます**。`kwik skill install` がエージェントのスキルディレクトリに `SKILL.md` を配置するため、エージェントは指示を受ける前から、パイプライン、価格、およびゲートをすでに把握しています。あなたはファイルを1つ作成するだけで、残りの工程はエージェントが実行し、各ステップのコストを報告します。

1. **CLIをダウンロードする** — ご自身でダウンロードが必要な唯一のツールです：

   ```bash
   curl -fsSL https://raw.githubusercontent.com/Kwik-Dev/kwik5-CLI/main/install.sh | sh
   ```

`/usr/local/bin`内の`kwik`を使用します。スクリプトの実行が完了すると`kwik version`が出力されます。`uname`を読み込み、GitHub Releasesから`kwik_<version>_<os>_<arch>.tar.gz`を取得するため、macOSまたはLinuxが必要です。Windowsを使用している場合は、WSL上でLinux版を実行してください。`KWIK_VERSION=0.2.5`はリリースを固定します。また、`/usr/local/bin`に書き込み権限がない場合に`sudo`を回避するための`KWIK_INSTALL_DIR=~/.local/bin`です。

2. **エージェントに契約書を手渡します** — `kwik skill install --for claude`、または `--for pi`、`codex`、`cursor`。

そのエージェントのスキルディレクトリ内にある `SKILL.md` と `tools.json` は、バイナリから直接書き込まれたもので、ネットワーク接続もライセンスキーも必要ありません。

3. **プロジェクトを作成** — `kwik new my-book && cd my-book`

→ テンプレート、ご利用のプラットフォーム向け Kwik Plugin モジュール、`.kwik/project.json`。

4. **ソースを記述する** — `book.fountain`、1ページにつき1シーン、キャストは `@tags` ([以下の形式](#4--the-fountain-scene)) として作成してください。

人間が編集するのは**唯一**のファイルです。それ以外のすべてはこのファイルから生成されます。

5. **画像を生成** — 4つの `kwik script run` チェーンを [この順序で](#5--the-four-chains-in-this-order) 生成します。

1ページあたり`page.psd`、アートサイズは1920 × 1280、そして`Solar2D/App/<book>/`ツリー全体が含まれます。

また、これだけは費用が発生する可能性がある唯一の手段であり、2つのバックエンドでは支払い方法が異なります。**Local**は無料です。`kwik setup`を実行すると、ご自身のマシンにGuaardvark `cloud-plus`バックエンドがインストールされ、ライセンスキーの入力は求められません（[04 — The local backend](04-local-backend.md)）。**Cloud**は**Kwik Cloud licence key**を使用してクレジットを消費します。最初のクラウドレンダリングを行う前に、一度だけ設定を行ってください。`kwik cloud login`を実行し、プロンプトが表示されたらライセンスキーを貼り付けます。入力したキーは画面に表示（エコー）されないため、シェルの履歴に残ることはありません。ライセンスキー、ベータ版のエンドポイント、およびエラー時の対応についてはこちらをご確認ください：[03 — The cloud](03-cloud.md)。

6. **実行する** — `kwik asset check && kwik run`

→ ブックを Solar2D Simulator で開きます。

### エージェントに続きを依頼してください

`kwik`はCLIであり、エージェントがオペレーターとなります。ステップ2では、パイプラインの内容、クレジットを消費する工程、および重要なゲート（判定ポイント）を定義するスキルをインストールします。その後はプロンプトがインターフェースとなります。ブックの内容を記述すれば、エージェントがショット3から6を実行し、それぞれの生成結果を報告します。

**ブックを作成します。** ストーリーと登場人物を入力し、コストが発生する前に停止するよう指示してください。

```text
Use the kwik skill. Create a book called biscuit-comes-home in ~/books, then write
book.fountain for six pages: Biscuit the cat comes home through the rain, one scene per page.
Cast the cat as @biscuit and the cottage as @cottage. Stop before anything that costs credits,
and show me the plan first.
```

**ページを生成します。** コマンドではなく、マシンに名前を付けてください。スキルがその順序を理解しています。

```text
Render the pages of biscuit-comes-home on the local backend. Run the four kwik script runs in
order — fountain2pages, create_layered_psd, layers2lua, render_pages. Dry-run anything that can
spend credits, and ask me before you spend.
```

**実行して確認してください。** ローンチと同時にゲートの確認も行います。

```text
Build biscuit-comes-home and open it in the Solar2D Simulator. Then run kwik asset check and
fountain2pages --check, and tell me which pages are still missing art.
```

これらは決して魔法ではありません。各プロンプトは上記のショットに対応しており、エージェントの正確性を担保する3つの要素は、言葉遣いではなくスキルに備わっています。それは、実行前にジョブのコストを見積もること、解決不可能なコスト（`@tag`）を拒否すること、そして生成された`Solar2D/App/`ツリーではなくソース（`book.fountain`）を編集することです。

### 4 — Fountainのシーン

```fountain
INT. COTTAGE - NIGHT

@ellie sets the lantern on the sill and looks out at @meadow.
```

`@ellie`と`@meadow`がキャストです。タグはキャストの`subject_id`（キャラクターのLoRAをロードする役割）に解決される必要があります。レンダリングの際、タグが解決できない場合に勝手にキャラクターを生成することはせず、そのタグの使用を**拒否**します。なぜなら、拒否は無料ですが、誤った画像を生成することはコストがかかるからです。

### 5 — 4つのチェーン（この順序で）

```bash
kwik script run fountain2pages      # book.fountain → Photoshop/<book>/<page>/page.{model.md,layers.yaml,audios.yaml}
kwik script run create_layered_psd  # → page.psd + png/          (the only PSD writer in the set)
kwik script run layers2lua          # → Solar2D/<book>/ models, components, assets
kwik script run render_pages --all  # → the art, 1920 × 1280, on the local GPU (free) or the cloud (2 cr/page)
```

費用が発生する可能性があるのは `render_pages` のステップのみで、実行前に価格が表示され、確認を求められます。ご自身のGPUをお持ちでない場合は、`--dry-run` を使用してください。必要なリソースが正確に表示され、料金は一切かかりません。

Fountainを編集した後、`kwik script run fountain2pages --check`を再実行してください。生成されたツリーがソースと一致しなくなった場合、何も書き込まずに終了コード1で終了します。これにより、リリース前にドリフト（差異）に気づくことができます。

### 次にリファレンスページを表示します

| あなたは | 読む |
|---|---|
| 1ページずつ手作業で行う場合、各工程の価格が表示されます。 | [02 — 最初のページ](02-first-book.md) |
| アートや動画を生成するエージェント | [11 — Assets](11-assets.md) |
| エージェントの設定方法 | [10 — Agents](10-agents.md) |
| プロジェクトやページを作成する別の方法 | [09 — 新規プロジェクト、新規ページ](09-new-project-and-pages.md) |
