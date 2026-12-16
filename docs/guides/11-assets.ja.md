---
title: "アセット：GPUがレンダリングし、ブックが消費します"
description: AIエージェントがローカルバックエンド上で、Kwik bookおよびそれ以外のあらゆる対象に対して、どのように画像やビデオを生成するか — 具体的なコマンド、ファイルの保存先、そしてテイクの可否を判断するゲートの仕組みについて解説します。
order: 11
audience: author, agent
updated: 2026-12-03
translation: machine
translated_model: gemma4:26b-mlx
source_hash: e5791ae9a3796b62
translated_at: "2026-12-16"
---

ジェネレーターは **Guaardvark** であり、その仕組みはブック形式ではありません。プロンプトを受け取り、ファイルを書き出す仕組みです。Kwikのスクリプトは、*ページ*（1920 × 1280のフレーム、キャストタグ、クロマフィールド、ブリードプレート）を理解し、ランタイムが参照する場所に結果を書き込むラッパーとして機能します。

1つのGPUを使用する方法には2通りあり、エージェントが出力内容に基づいて最適な方法を選択します。

| 制作内容 | ask | 取得される契約 |
| --- | --- | --- |
| Kwik book 用のアセット | `kwik script run …` | ページジオメトリ、キャストアイデンティティ、クロマ、アセットツリー、ゲート |
| サイト、プレゼン資料、ゲーム、動画など、あらゆる用途に活用できるアセット | Guaardvarkから直接（MCP、REST、またはUI経由で） | プロンプトを入力するだけでファイルが出力されます。ページモデルやブックの概念はありません。 |

## ジェネレーター、3つのドア

同一のハードウェア、同一のGPU、同一のモデルレジストリを使用します。エージェントが既に使用しているものをそのままお使いください。

| door | 概要 | for |
| --- | --- | --- |
| **MCP** | `python -m backend.mcp http` を実行すると `127.0.0.1:8788/mcp` に接続されます。また、Claude Desktop/Code、Cursor、Zed では stdio も利用可能です。 | MCPツールを備えたエージェント。`llx mcp install` を実行すると、クライアント設定が書き込まれます。 |
| **REST** | `POST /api/batch-image/generate/prompts`、`POST /api/batch-video/generate/text`、そしてステータス確認用のルート | curl、スクリプト、CI |
| UI | the Studio in a browser (`http://localhost:5173`) | 映像を見ている人 |

ここで重要となるMCPツールは以下の通りです：

| tool | returns | 用途 |
| --- | --- | --- |
| `generate_image` | 画像のURL、または `wait_for_result=false` を指定したバッチID | 1ページのプレート、1枚のイラスト、1つのテクスチャ |
| `edit_image`, `inpaint_image`, `outpaint_image` | 編集後の画像 | リロールする代わりに、テイクを変更します |
| `remove_background` | キー付きのPNG | 切り抜きキャラクター、透過アセット |
| `generate_video` | 設計上、即座にバッチIDを取得できます | テキストから、または `first_image`/`last_image` からのクリップ |
| `generate_animation` | 短いフレームモーフィングのループ | 動画ではなく、GIF形式のループ再生です |
| `get_generation_status` | バッチ、そのアイテム、および各ファイル | 再送信なしでのポーリング |
| `start_film_crew`, `generate_music_video` | 制作業務 | マルチショットの作品、ビートに同期したクリップ |

有料版の境界線について、2つの重要な事実があります。それは、**ローカル生成は無料かつオフライン**（ご自身のGPUと電力を使用）であること、そして**クラウド生成はクレジット制**であることです。クレジットの消費目安は、ページ画像が2、ナレーションの開始1分につき1、ビデオの1秒につき5、Cast LoRAが40となります。Kwikのクラウドに関する詳細は [03 — The cloud](03-cloud.md) をご覧ください。このページはローカル生成に関するものです。

## 画像をアップロードしてください

```text
generate_image(prompt="a cottage at dusk, warm windows, wet cobbles, mist at the fence line",
               width=1280, height=768, style="artistic")
→ /api/batch-image/output/…/cottage_dusk.png
```

エージェントフレームワーク以外のすべての機能についても、同様にREST経由で利用可能です。

```bash
curl -sS -X POST http://localhost:5000/api/batch-image/generate/prompts \
  -H 'Content-Type: application/json' -H "X-API-Key: $GUAARDVARK_API_KEY" \
  -d '{"prompts":["a cottage at dusk, warm windows, wet cobbles"],"width":1280,"height":768}'
# → {"batch_id":"…","status":"queued", …}   then poll the batch's status route for the file
```

サイズは自由な数値ではなく、`256 384 512 640 768 896 1024 1280 1536` のいずれかの列挙値である必要があります。プロンプト内でサイズが指定されていない限り、それ以外の数値を入力すると両方のサイズが 1024 にリセットされます。

**Identityはフレーズではなく、パラメータです。** ページをまたいで同一性を維持する必要があるキャラクターは、Cast Libraryから数値ID（例: `subject_ids: [3]`）によって指定します。これにより、対応するLoRA、トリガー、およびビジョン・バイブルがロードされます。プロンプトに名前を記述しただけでは、LoRAはロードされません。Kwik bookの場合、IDは`book.yaml`の`cast:`ブロックに記述します。これにより、パイプラインが自動的にIDを渡します（リテイクの際は`--subject-ids`で上書き可能です）。

## クリップをリクエストする

```text
generate_video(prompt="the cat bounds out of frame left, camera locked, green screen",
               model="wan22-14b-i2v", aspect_ratio="16:9", duration_frames=25,
               num_inference_steps=4, first_image="…/p3_bg.png")
→ {"batch_id":"…","deep_link":"/studio/…"}
```

```bash
curl -sS -X POST http://localhost:5000/api/batch-video/generate/text \
  -H 'Content-Type: application/json' -H "X-API-Key: $GUAARDVARK_API_KEY" \
  -d '{"prompts":["the cat bounds out of frame left, camera locked"],"duration_frames":25,"fps":16}'
```

ビデオは**意図的に**即座にバッチIDを返します。これは、110秒かかるレンダリングを待機していると、ツール呼び出しがタイムアウトしてしまうためです。ステータスの確認には、リクエストの再送信ではなく、必ず `get_generation_status` によるポーリングを行ってください。

すべての設定値は、選択されたモデルの仕様と照らし合わせて検証されます。対応していないアスペクト比や、最大クリップ長を超える長さ、無音のファミリーに対する `audio=true` の指定など、誤ったクリップを生成する代わりに、エラーメッセージが1文で表示されます。Apple Silicon環境で動作するローカルプロファイルは、`wan22-14b-i2v`、512 × 288、25フレーム、16 fps、4ステップであり、M5 Proでは**1クリップあたり約110秒**かかります。5BファミリーはMPS環境下では黒い画面またはノイズを生成します。GPUホストでは異なる配信プロファイルが適用されるため、ローカルのプロファイルをそれに合わせて「修正」しないでください。

## ブック用ではありません

これらを実行するために、Kwikのインストールやプロジェクトの作成、`book.yaml`の用意は必要ありません。生成して、ファイルを取り出し、そのまま使用してください。

```bash
# a hero image for a site
generate_image prompt="abandoned observatory on a cliff, fog, wide establishing shot" width=1536 height=1024
# a 4-second clip for a landing page
generate_video prompt="slow push-in on the observatory dome, fog drifting" aspect_ratio="21:9" duration_s=4
```

ファイルパスは guaardvark のものです。利用するプロジェクトの要件に合わせて、移動またはトランスコードを行ってください。ここで一つ、Kwik が身をもって学んだ重要な教訓を共有しておきます。それは、**アルファチャンネル付きのビデオは存在しない**ということです。H.264 や H.265 は `yuv420p` であり、Theora にはアルファプレーンがありません。そのため、別のプレートの上に配置する必要がある被写体は、平坦なフィールド上でレンダリングされ、実行時にキーイングを行う必要があります。その色は白ではなく、必ず `#00B140` にしてください。

## ローカルとクラウドの切り替え

`book.yaml` には切り替えスイッチも `backend:` キーも存在しません。**コマンドそのものが選択肢となります。** 一度に一つのジョブを実行するため、Guaardvark でビルドしたブックは、高価なクリップを一つ購入した後は、それ以外のすべての作業を自身の GPU で継続することができます。

| what | ローカル環境 — Guaardvark、無料版 | Kwik Cloud — クレジット |
| --- | --- | --- |
| ページアート | `kwik script run render_pages` | `kwik cloud render --book B --page P [--kind plate]` |
| ビデオクリップ | `kwik script run render_local --page p3 [--chroma]` | APIまたはMCP経由での`video_clip`ツール — **まだ`kwik`の動詞は実装されていません** |
| narration | `kwik script run render_audio --generate` | `tts_speak`、API/MCP |
| music | 同じエンベロープを介したローカルのミュージックモデル | `music_bed`, API/MCP |
| upscale | `kwik script run upscale_plates --engine guaardvark` | `upscale`, API/MCP |
| LoRAを適用 | ご自身のGPUで、ご自身のスケジュールに合わせて。 | `cast_train`, API/MCP |

`kwik cloud render` は、**`cast_render` のみ**を送信します。つまり、ページ画像 (`--kind plate`) またはフラットなクロマ素材 (`--kind flat`) です。右側のカラムにあるその他の項目はすべてクラウドカタログに存在し、`POST /v1/jobs` または `/mcp` を通じてアクセス可能です。これらはまだ CLI のコマンドには紐付けられていません。存在しないフラグを探させるような誤った説明は、ガイドとして不適切です。

ローカル環境からクラウドへアクセスされることは一切なく、クラウドから guaardvark に触れることもありません。これはコード上の D14 という原則です。費用が発生する可能性のあるジョブは、必ずユーザーが入力したコマンドである必要があり、フォールバックとして実行されることはありません。

```bash
kwik script run render_pages --all                 # free: your GPU, your electricity

kwik cloud render --book my-book --page p7 --dry-run   # the price, before anything is sent
kwik cloud render --book my-book --page p7             # {"job_id": …}, credits held
kwik cloud wait <job_id> --download out/p7             # the file lands where you say

kwik script run render_local --all-pending         # back to local; the key was never needed
```

**`--dry-run` は、その架け橋となります。** このコマンドは、ネットワーク通信を行うことなく、`credits_estimated` を含めたリクエスト内容を表示します。プロジェクトが存在しない、該当するページがない、あるいはシーンがないといった理由でレンダリングが不可能な場合は、エラー（exit 3）として終了します。そのため、クラウドでの実行にどれくらいのクレジットが必要かを、コストをかけずに事前に確認できます。

### 切り替えることで、具体的に何が変わるのでしょうか？

- **Cloud side: endpoint and key are sticky state.** `kwik cloud status` prints the endpoint and a key fingerprint; `kwik cloud login --endpoint <url>` stores a different one (production, or `…-stage.kwiksher.workers.dev` for the beta), `KWIK_CLOUD_URL` overrides it for one shell, and `kwik cloud logout` forgets the key. A stored endpoint that no longer answers looks like this, and it is worth reading as "wrong endpoint", not "cloud is down":

  ```
      endpoint: http://localhost:8787
      key: key:…_key
  warn cannot reach http://localhost:8787
  ```

- **ローカル環境：フラグではなく環境変数を使用します。** `GUAARDVARK_SERVER`、`GUAARDVARK_URL`、`GUAARDVARK_CLI`、`GUAARDVARK_VIDEO_DIR`（詳細は [Running it all locally](https://kwiksher.com/cloud-sandbox/reference/oss/local/) を参照）これらをエクスポートしたままでも、クラウド版を利用している間に追加料金が発生することはありません。また、サインインの状態によってスクリプトの動作が変わることもありません。

- **インストールやアンインストールの必要はありません。** Guaardvark が実行されていても `kwik cloud render` はそれを使用しません。また、サインイン済みのキーがあっても `render_pages` がネットワークにアクセスすることはありません。

### 存在しないものは、誰も追い求めません。

- **グローバルなバックエンド設定はありません** — `kwik config` でも、ブックごとのキーでもありません。`book.yaml` はブックの内容を記述するものであり、GPUの場所を指定するものではないからです。
- **`kwik setup --cloud-only`** が指定されている場合、ビルドは行われません (`SPEC.md` §30.4)。現在の「Cloud only」の設定では、`GUAARDVARK_*` をエクスポートせず、`kwik cloud …` を使用することを意味します。
- ローカルでのレンダリングに失敗した場合、クラウドへの自動リトライや、どちらを使用するかを自動で選択する機能はありません。

## Kwik book：3つのチェーン

Everything under `Solar2D/App/<book>/` is **generated**; the sources own the content. An agent that edits the generated tree has broken the contract that `--check` exists to enforce.

| chain | commands | writes |
| --- | --- | --- |
| 静止画（各ページ） | `fountain2pages` → `create_layered_psd` → `layers2lua` | `Photoshop/<book>/<page>/{page.model.md,page.layers.yaml}`, `page.psd` + `png/`, then the Lua and assets |
| 背景アート（プレート） | `render_pages` → `upscale_plates` | ページサイズに合わせた `art/bg.png`、その次に塗り足しプレート |
| video | `video_stories` → `render_local` → `to_ogv` | `out/<slug>/{clip.mp4,clip.ogv,meta.json}`, then `assets/videos/<slug>.ogv` |

```bash
# stills: the source is a Fountain, the output is a PSD and a page tree
kwik script run fountain2pages            # book.fountain → Photoshop/<book>/<page>/page.{model.md,layers.yaml,audios.yaml}
kwik script run create_layered_psd        # page.layers.yaml → page.psd + png/  (the only PSD writer in the set)
kwik script run layers2lua                # page.psd → Solar2D/<book>/ models, components, assets
kwik script run fountain2pages --check    # write nothing; exit 1 if the tree drifted from the source

# plates: 1920 × 1280 art, then the 2776-wide bleed plate so the bleed is a crop
kwik script run render_pages --all                 # one page id, or --all for p4..p8, cover, back
kwik script run render_pages p3 --dry-run          # what it would ask for, and what it would cost (nothing, locally)
kwik script run upscale_plates --all               # --engine guaardvark for a model upscale, --check to verify only

# video: direction from book.video.yaml, takes from the GPU, Theora for the runtime
kwik script run video_stories --app                # book.video.yaml + fountain → stories.yaml, requests/*, the app tree
kwik script run render_local --list                # N/N done, per page
kwik script run render_local --page p3             # render, then encode
kwik script run render_local --page p3 --chroma    # a flat #00B140 take, for a keyed character
kwik script run render_local --all-pending         # drain the queue
kwik script run to_ogv all                         # mp4 → theora, then verify
kwik script run chroma_key probe out/p3/clip.ogv --color '#00B140'
```

**この順序は推奨事項ではなく、強制されます。** `clip.ogv` が `clip.mp4` よりも古い場合、古いクリップはレンダリングのバグと区別がつかないため、`video_stories --app` は実行を拒否します。

### ファイルの出力先

| file | 何がそれを消費するのか |
| --- | --- |
| `Photoshop/<book>/<page>/page.psd` | Photoshop + Kwik Exporter — PSDは、いつでも開いて編集できる制作の基盤です |
| `Solar2D/App/<book>/models/`, `components/`, `commands/` | PSDから出力されるランタイムのページツリー |
| `Solar2D/App/<book>/assets/images/<slug>/…` | page images and video posters (`<slug>_video.png`) |
| `Solar2D/App/<book>/assets/videos/<slug>.ogv` | `plugin.movie` — デコード可能な唯一のフォーマットです |
| `Solar2D/App/<book>/assets/audios/<name>.wav` | ナレーション（1ページにつき1つ）、`didHide` で停止 |

### エクスポート先は同じパスにあります

PSD単体ではページにはなりません。`create_layered_psd` はドキュメントを書き出し、`layers2lua` はレイヤーデータから出力を行います。もしアートワークが **Photoshop** 内で作成または調整された場合、そのパネルが公開作業を担います。そして、エージェントはクリック操作なしでそのパネルを制御できます。

```bash
kwik exporter status                    # is Photoshop running, is the panel there
kwik exporter export p3 --images --code # export one page
kwik exporter ping --wait 30            # wait for the panel to answer
kwik exporter run <verb> --arg k=v      # any panel verb, by name
```

両者が一つに繋がります。生成されたPSDを直接開き、手作業で修正してからパネル経由で書き出すこともできれば、Photoshopを一切開かずにエージェントがIPCを介して同様の書き出しを行うことも可能です。

## 完了とする前に

「生成に成功しました」という表示だけでは証拠にはなりません。キャプチャ画像こそが証拠となります。

```bash
kwik script run fountain2pages --check && kwik script run layers2lua --check   # sources and tree agree
kwik script run render_local --list                                          # N/N renders done
kwik screenshot --pages                                                      # a capture per page
kwik run                                                                     # the Simulator, with the project's log
```

プロダクションモードでのレンダリングが完了し、キャプチャ画像が意図した通りであること、SimulatorのログにLuaのエラーが出ていないこと、そしてゲートを通過していること。これらが揃って初めて、1つのページが完成したと言えます。 ページが空白になったり、引き伸ばされたり、音が鳴らなかったりといったトラブルの原因（スケール、`imgDir`、ムービンプラグインのリソース相対パス、不適切なライフサイクルフックでのナレーション停止など）は、プロジェクトテンプレート内の `SKILL.md` にまとめられています。これは `kwik5` と併せて習得しておくべき非常に重要なスキルです（[10 — Agents](10-agents.md) を参照）。

## 実際のページ上での動作は同じです

Everything above is generic — a prompt in, a file out. The manual carries the same calls worked through on the public reference book [`Kwik-Dev/biscuit-comes-home`](https://github.com/Kwik-Dev/biscuit-comes-home), one page per asset class, with every prompt, path, md5 and profile quoted from that repository so you can open the file and check the claim:

| asset | 実践的な例 | 解決策 |
| --- | --- | --- |
| image | [生成: 画像](https://kwiksher.com/cloud-sandbox/reference/tutorial/generate_image/) | テクニカルモデルそのものがプロンプトです。プレートには `subject_ids: []` を使用します。2776 × 1440 のブレードが、なぜ一つの拡大画像のクロップであるのかについて。 |
| video | [生成: ビデオクリップ](https://kwiksher.com/cloud-sandbox/reference/tutorial/generate_video/) | ローカルおよびデリバリーのプロファイルを並べて表示し、記録されたリクエストボディ、chroma probe、そして2つの `plugin.movie` トラップを確認します。 |
| 効果音 | [生成: 効果音](https://kwiksher.com/cloud-sandbox/reference/tutorial/generate_sfx/) | SFXはユーザーが用意するファイルです。CC0ライブラリとその`kwik setup`メニューは、あらかじめ用意されているものであり、作成するものではありません。 |
| LoRAを適用 | [生成: Cast LoRA](https://kwiksher.com/cloud-sandbox/reference/tutorial/generate_lora/) | subject id、trigger、descriptionはそれぞれ独立した要素です。idには8つのビューからなるデータセットが紐付いています。 |

4つの要素すべてを支える基盤となるのは、1つのFountainスクリプトと1つのvideo-direction YAML、そしてそれらから生成されたすべてのモデル、layers YAML、PSD、Luaファイル、リクエストボディです。その内容は [One script, every asset](https://kwiksher.com/cloud-sandbox/reference/tutorial/generate_pipeline/) に集約されています。これによって、上記のプロンプトは作り話ではなく、実際に引用可能なものとなっているのです。つまり、同じものが二度作成されることはありません。

プレート、それが変化した後のページ、クリップのフレーム、そしてLoRAの学習に使用された8つのビュー — すべてはそのブックから、すべてがここに集約されています：

{{< artifact src="img/biscuit/p2-art-bg.jpg" caption="**The plate** — `Photoshop/biscuit/p2/art/bg.png`, the porch with no characters in it. This is what `## Plate Prompt` and `subject_ids: []` produce: a background, not a scene. The 2776 × 1440 bleed the device sees is a crop of one enlargement of this frame, never a mirror or a repeat." >}}

{{< artifact src="img/biscuit/p2-page.jpg" caption="**The page** — the same plate with two keyed sprites and a caption layer on top. The characters were never in the render above; they arrive as cut-outs placed by `page.layers.yaml`. That split is what keeps a character consistent while the background changes." >}}

{{< artifact src="img/biscuit/bounds-out.jpg" caption="**A frame of the clip** — `out/biscuit-bounds-out/`, the puppy bounding out of the grass. Its `meta.json` records the take that was chosen, the batch it came from, and the local profile it ran on: `wan22-14b-i2v`, 512 × 288, 25 frames, 4 steps, 110.6 s." >}}

{{< artifact src="img/biscuit/cast-biscuit-views.png" caption="**The eight views** — one character's reference set (`docs/evidence/cast_biscuit.png`), the input a Cast LoRA is trained on and the thing an identity check compares a page render against. The order is fixed: face forward, body front, face three-quarter, body three-quarter, face profile, body side, body back, detail outfit." >}}
