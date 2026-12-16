---
title: 最初のページ
description: たった1ページから — 作成、レンダリング、ナレーション、音楽、実行まで — すべての工程で事前に価格が表示される安心設計
order: 2
audience: author
status: partly available (see per step) — D14/D18 steps are not built
updated: 2026-11-24
translation: machine
translated_model: gemma4:26b-mlx
source_hash: 68572ab60ee72459
translated_at: "2026-12-16"
---

# 最初のページ

1ページを、低コストで完結させる：アートに2クレジット、ナレーションに1クレジット、BGMに1クレジット。合計4クレジット、わずか40セントです。このプロセスを、残りの9ページでも繰り返すだけです。

**ステップ3、4、7はKwik Cloudと通信するため、ライセンスキーが必要になります。** 無料枠では30クレジットが付与されており、このページの内容をすべて完了するには十分なため、追加で購入する必要はありません。ステップ1、2、5、8では、キーやアカウント、ネットワーク接続は一切必要ありません。[03 — The cloud](03-cloud.md) では、キーの取得方法（`kwik cloud login`）と、無料クレジット消費後の料金について説明しています。

| step | command | cost | key? | status |
| --- | --- | --- | --- | --- |
| 1 | `kwik new my-book` | free | no | **available** |
| 2 | `kwik book set my-book p1 --tags ellie,meadow --action "@ellie walks through @meadow."` | free | no | **available** |
| 3 | `kwik render --book my-book --page p1` | 2クレジット (クラウド) / 無料 (ローカル) | **はい** — クラウド | クラウドは**利用可能**ですが、ローカル版は**ビルドしないことになりました** |
| 4 | `kwik cloud wait <job_id> --download .kwik/out` | free | **はい** — クラウド | **available** |
| 5 | `kwik build` — アップスケール、裁ち落としクロップ、レイヤー、`page.psd`、Lua、md5ゲート | free | no | **ビルドしないことを決定しました** (D18) |
| 6 | `kwik music --page p1 --duration 30 --loop` | 1 クレジット / 無料 | クラウド限定 | **ビルドしないことを決定** (D15) |
| 7 | `kwik cloud tts --page p1` | 1 クレジット / 無料 | **はい** — クラウド | 構築しないことを決定しました |
| 8 | `kwik asset check && kwik run` | free | no | **available** |

## 1. プロジェクトを作成 — 無料

```bash
kwik new my-book
cd my-book
```

テンプレートをクローンし、使用するプラットフォーム向けの **Kwik Plugin** モジュールをインストールして `.kwik/project.json` を作成します。ライセンスキーは不要です。データが外部に送信されることもありません。

**Solar2D Simulator**は、[solar2d.com](https://solar2d.com/#download)とは別にダウンロードする必要があります。`kwik new`を実行してもインストールされません。詳細は[01 — Install](01-install.md#requirements)をご参照ください。

## 2. 1ページ作成 — 無料

```bash
kwik book set my-book p1 \
  --tags ellie,meadow \
  --action "@ellie walks through the wildflower meadow below @meadow, picking flowers."
```

2つのルールがありますが、どちらもローカルで実行されるため、事前に費用を支払う必要はありません。

- **アクション内のすべての `@tag` は `--tags` に含まれている必要があります** — レンダリング時にキャラクターを勝手に生成してはいけません。
- **アイデンティティはタグを通じてのみ入力されます。** `@tag` はキャストメンバーの `subject_id` に解決され、LoRA はバックエンドによって適用されます。プロンプトにトリガー名（`ellie_v1`）を直接記述すると、Cast レジストリをバイパスしてしまうため、バグとなります。

`kwik book set` は、シーンの JSON ファイルと、レイヤー構造を持つページの場合は `page.layers.yaml` を書き出します。

## 3. アートをレンダリング — 2クレジット、または無料

```bash
kwik render --book my-book --page p1              # --local / --cloud / --auto (default)
```

`kwikcast` は、シーンをプロンプトと**派生シード**（`sha256(book, page, layer, prompt, model, attempt)`）に構成します。これにより、同じ入力からは常に同じ画像が生成され、新しい試行は毎回異なる画像が生成されるのではなく、明示的な `attempt` のインクリメントとして扱われます。

**このステップではライセンスキーが必要です。** 一度 `kwik cloud login` を実行してサインインすれば、無料の30クレジットでこのレンダーの費用を賄えます。ローカルのアート（`--local`）であれば無料ですが、まだ実装されていないため、`--auto` を使用するとステップ3がクラウドに送信されます。コマンドを実行すると価格が表示され、実行前に確認が求められます。拒否しても費用は一切かかりません。

クラウドから返されるのは1536×1024のPNGです（`page`プリセット：1920×1280のページフレームの正確に0.8倍）。1920×1280へのアップスケールと、そこからクロップされた2776×1440のブリードプレートの作成は、クラウドではなくステップ5においてお客様のマシン上で行われます。

## 4. お楽しみに — 無料

```bash
kwik cloud wait <job_id> --download .kwik/out
```

終了コードが仕様となります。`0`は成功、`4`はネットワークエラー、`5`は拒否、`7`はクレジットが返却された上でのジョブ失敗を示します。ジョブが失敗した場合、料金は一切請求されません。

## 5. ページを完成させる — 無料（決定済み、未構築）

`kwik build` は、以下の決定論的なステップを実行します。まず、アップスケール（デフォルトでは Lanczos、またはローカルのバックエンドのアップスケーラー、あるいは有料のクラウドによるもの）を行い、その拡大されたファイルからブリード（にじみ）分をクロップします。次に、レイヤーごとに PNG を作成し、**Adobe 製品を所有していない場合でも** `page.psd` を生成します。最後に、書き出された Lua ファイルの作成と、インストール済みの画像がソースと一致しなくなった場合にエラーとなる md5 アセットゲートの実行を行います。

承認されたブックの基盤となっている、信頼性の高い2つの不変の要素：

- **ブリードはクロップであり、ミラーやタイルではありません** — リフレクション（鏡面）は、その定義上、画像を複製するものだからです。
- **レイヤーのプロパティに `xScale`/`yScale` は含まれません** — プラグインはコンテンツのスケールを適用します。軸ごとにスケールを設定する方式では、ジオメトリのデバッグが困難になるためです。

## 6. スコアリング — 1クレジット、または無料（作成済みであり、構築は不要）

```bash
kwik music --page p1 --duration 30 --loop      # a bed, 1 credit per *started* minute
```

30秒のベッドは2クレジットではなく**1クレジット**です。1分に満たない場合でも1分としてカウントされ、下限はありません。ベッドは生成されます（ACE-Step）。**効果音はモデルからではなく、ライブラリから提供されます**。セットアップ時に選択する厳選されたCC0セットを使用するため、`thunder`や`crickets`などのコストはかかりません。ローカルでの生成（Stable Audio Open）も可能ですが、これはデフォルトではなくオプトイン形式です。テイクごとにドアの音が変わるような仕様ではありません。

```bash
kwik sfx list
kwik sfx add thunder            # from the CC0 library, or a folder you pointed at
```

## 7. ナレーションを追加 — 1 クレジット（決定済み、未作成）

```bash
kwik cloud tts --page p1                       # default voice: af_heart
kwik cloud tts --page p1 --voice am_michael    # a Kokoro voice id, validated before you are charged
```

ボイスは、31種類の中から厳選された**Kokoro独自のボイス**（デフォルトの `af_heart`、`af_nicole`、`am_michael`、`bf_emma`）のみが使用可能です。指定されたボイスがリストに存在しない、または提供されていない場合は、**クレジットが差し引かれる前**にエラーとして拒否されます。そのため、ワーカーが再生できないボイスに対して料金が発生することはありません。

## 8. 無料で実行する

```bash
kwik asset check      # the asset graph agrees with the sources
kwik run              # the Simulator
```

ページを確認してください。レイアウト、キャプションの読みやすさ、およびzオーダーは視覚的にしか判断できません。数値によるチェックでは、プレートによってキャプションが切り取られている状態を検知することができません。

## ブック全体の価格

リファレンスモデルは、見開き9ページに表紙と裏表紙を加えた構成です。画像40枚、ナレーション10分、そして4秒のクリップ10個で構成されています。

|  | credits | ≈ |
| --- | --- | --- |
| 40 images × 2 | 80 | $8 |
| 10分間のナレーション × 1 | 10 | $1 |
| 10 beds × 1 | 10 | $1 |
| 4秒のクリップ × 5枚/秒 | 200 | $20 |
| **total** | **~300** | **~$30** |

最初の30クレジットは無料です（お客様ごとに1回限り、D16）。これだけで、上記のループの目的である、レンダリング、ナレーション、音楽付きのページを1ページ分フルで作成するのに十分な量です。

## アセットの出力先

各ページによって生成されるすべてのデータは、プロジェクトディレクトリ内に保持されます。グローバルに扱われるのは、クラウドの認証情報 ([03 — The cloud](03-cloud.md#where-it-is-stored)) と、`kwik` が唯一インストールを行う Python 環境である `~/.kwik/venv` の2つのファイルのみです。以下は、ステップ1の `my-book/` であり、リファレンスブックにおける現在のパスの状態を示しています。

```
my-book/
├── .kwik/                                 state, not the book
│   ├── project.json                       `kwik new` — what makes a directory a project
│   ├── scenes/<book>/<page>.json           `kwik book set` (step 2)
│   ├── out/                                `kwik cloud wait --download` (step 4)
│   ├── logs/                              simulator.log, screenshot.png, recording.mp4
│   └── exporter/                          the panel ↔ CLI mailbox
├── Photoshop/<book>/<page>/
│   ├── <page>.psd                         the designer's master — yours, or the Exporter's
│   ├── art/                               page art as it arrived (bg.png, bg-large.png)
│   └── png/<layer>.png                    one PNG per layer, after the bleed crop
├── Solar2D/App/<book>/
│   ├── components/<page>/layers/*.lua     the emitted Lua, one file per layer
│   ├── assets/images/<page>/<layer>.png   what the app actually loads
│   ├── assets/audios/                     narration and music beds
│   └── assets/videos/                     clips, including the .ogv
├── UXP/                                   the Exporter panel (.ccx), installed by `kwik new`
└── BookServer/  docs/                   the template's own data and docs
```

どのステップで何が残るのか：

| step | writes | where |
| --- | --- | --- |
| 1 `kwik new` | プロジェクト、`.kwik/project.json`、`UXP/` | ディレクトリ全体 |
| 2 `kwik book set` | シーンのJSON、およびレイヤー構造を持つページの場合は `page.layers.yaml` を使用します | `.kwik/scenes/<book>/<page>.json` |
| 3〜4件のレンダリングとダウンロード | クラウドでレンダリングされたPNG | `.kwik/out/`, then the page's `Photoshop/<book>/<page>/art/` |
| 5 `kwik build` | アップスケールおよびブリード裁ち落とし処理済みのレイヤーPNG、`page.psd`、レイヤーごとのLuaファイル、およびmd5マニフェスト | `Photoshop/<book>/<page>/png/`, `Solar2D/App/<book>/assets/images/<page>/`, `Solar2D/App/<book>/components/<page>/layers/` |
| 6 `kwik music` | ベッド | `Solar2D/App/<book>/assets/audios/` |
| 7 `kwik cloud tts` | ナレーション | `Solar2D/App/<book>/assets/audios/` |
| 8 `kwik run` | シミュレーターのログ、録画、スクリーンショット | `.kwik/logs/` |

そのツリーについて、知っておくべき2つのポイント：

- **`Solar2D/App/<book>/assets/` is the book.** `Photoshop/` is source and `.kwik/` is state; neither ships. The reference book's installed images are ~58 MB for ten pages — check with `du -sh Solar2D/App/<book>/assets` when you wonder where the disk went.
- `.kwik/` を削除しても、ページそのものが削除されるわけではなく、ページ定義が削除されるだけです。`kwik book` や `kwik render` が読み込むのはシーンの JSON ファイルであり、ログはあくまでログに過ぎません。`Photoshop/` 内のアートワークや、アプリがロードするアセットには一切影響を与えません。

ステップ5から7はまだ構築されていないため（D18、D15）、現在はテンプレートのPythonスクリプトとExporterパネルによってこれらのパスが書き込まれています。これらは同一のパスです。つまり、`biscuit-comes-home` が構築された方法と同じであり、上記のレイアウトが計画ではなく事実として提示できる理由でもあります。

## リファレンスブックの実際のファイル

以下はすべて、上記のループによって**`biscuit-comes-home` の 1 ページ目**で生成されたものです。このページの Fountain シーンは、ステップ 2 と同じアクションである *“@ellie walks through the wildflower meadow below @meadow, picking flowers”* です。これらはモックアップではなく実際のファイルであり、オーディオとビデオを再生できます。

各ファイルには、そのファイルを作成するための本ガイドのコマンドと、現在のそのコマンドのステータスが表示されています。ファイル自体は、それらのコマンドが実装される前にテンプレートのPythonスクリプトとExporterパネルによって作成されたものですが、パスは同一です。これらを併記しているのは、そのことを示すためです。

**ループの実行前**に、ステップ2でシーンが作成されます。`kwik book set` はタグ、アクション、そしてレンダリングの再現性を可能にするシードを記録します。**現在**、CLIで利用可能な機能は以下の通りです：

```bash
kwik book set my-book p1 --tags ellie,meadow --action "@ellie walks through @meadow"
```

{{< artifact src="img/biscuit/p1-page.jpg" caption="**The page, finished** — one 1920×1280 plate, one keyed character layer, one caption layer, composed and readable. At `/cloud-sandbox/` this page runs: caption, z-order and legibility are checked by eye, because no numeric gate can see a caption clipped by its plate." >}}

**ステップ 3 — アートワーク**。まず 1536×1024 で `zimage-turbo` を 1 回レンダリングし、その後 1920×1280 のページフレームに合わせて 1 回アップスケールします。キャラクターは含まれません。キャラクターはレイヤーとして追加されるため、草原の背景を再利用したり、ライティングを変更したりすることが可能です。**利用可能なオプション** — `--cloud` は現在利用可能です。`--local` にはバックエンドが必要で、デフォルトは `--auto` です。

```bash
kwik render --book my-book --page p1 --cloud    # 2 credits, printed before it spends
```

{{< artifact src="img/biscuit/p1-art-bg.jpg" caption="`Photoshop/biscuit/p1/art/bg.png` — the background plate, rendered from the `@meadow` subject only. The 2776×1440 bleed is a *crop* of a larger approved source (`bg-large.png`), never a reflection." >}}

**ステップ 5 — レイヤー**。キャラクターごとに1つの切り抜きを作成します。これはフラットな `#00B140` の領域をキーとしており、それぞれ1つの PNG ファイルと1つの Lua ファイルで構成されます。小道具は PSD のピクセルをそのまま使用します。`x`/`y` はレイヤーの中心を示し、軸ごとのスケール設定はありません。これにより、ジオメトリのデバッグが容易になっています。**構築ではなく、決定事項** (D18):

```bash
kwik build      # upscale, bleed crop, per-layer PNG, page.psd, Lua, md5 gate
```

{{< artifact src="img/biscuit/p1-layer-ellie.png" alt="Ellie, keyed out of the plate: a seven-year-old in a sage pinafore and yellow ribbon, holding a bunch of wildflowers" caption="`Solar2D/App/biscuit/assets/images/p1/ellie.png` — 500×668, RGBA, chroma-keyed. The `.lua` beside it carries exactly these pixels: `x = 1125, y = 704, width = 500, height = 668, anchorX = 0.5`." >}}

**ステップ 7 — ナレーション**。Kokoroがキャプションを読み上げます。音声はKokoro idによって指定されます。クレジットが表示される**前**に配布リストと照合されるため、タイポ（入力ミス）があっても問題ありません。**構築ではなく、決定：**

```bash
kwik cloud tts --page p1                        # af_heart by default
kwik cloud tts --page p1 --voice am_michael     # a Kokoro voice id, validated first
```

{{< artifact type="audio" src="img/biscuit/p1-narration.mp3" caption="`assets/audios/narration_p1.wav` — 9.05 s of Kokoro narration for this page. The voice is Kokoro's own id (`af_heart` is the default), validated before any credit is held." >}}

**ステップ 6 — BGM（ミュージックベッド）**。ACE-Stepはページごとにスコアを算出します。1分未満でも1クレジットとしてカウントされるため、30秒のBGMは1クレジットとなります。**決定済み、未構築** (D15):

```bash
kwik music --page p1 --duration 30 --loop    # 1 credit, or free locally
```

A narration file and a music bed differ only in which of those two commands wrote them: both land in `Solar2D/App/<book>/assets/audios/`, and both are metered per *started* minute.

**まだ `kwik` コマンドが用意されていないクリップです。** ビデオジョブは単色の緑色のテイクを返し、アプリが実行時に `filter.chromaKey` でキー処理を行います。これが指定のフォーマットであるため、このクリップは意図的に緑色になっています。ツールは `video_clip` として指定されています（5 クレジット/秒、最大 15 秒まで。したがって、本製品で許可されている単一クリップの最大値は 75 クレジットです）が、対応する CLI サブコマンドはまだ存在しません。現在は ComfyUI のジョブとして実行され、出力は `out/` に保存されます。その後、アプリのコピーは libtheora を含む ffmpeg を使用して Theora 形式にエンコードされます。これはまさに `kwik script run to_ogv` がラップしている処理そのものです。`plugin.movie` が両方の設定を必要とするため、`-pix_fmt yuv420p` と `-ac 2` も含まれています。

```bash
ffmpeg -i clip.mp4 -c:v libtheora -q:v 7 -pix_fmt yuv420p \
       -c:a libvorbis -ac 2 clip.ogv
```

{{< artifact src="img/biscuit/p1-clip.mp4" poster="img/biscuit/p1-clip.jpg" caption="`out/ellie-picks-wildflowers/clip.mp4` — 1.6 s, the character on `#00B140`. A transparent `.ogv` is not a thing: Theora has no alpha channel and `plugin_movie` decodes through theoraplay, so the key is the only way to put a clip over a page." >}}

これによって、上記の表では説明できなかった3つのことが分かります。まず、キャプションはアートに焼き込まれたテキストではなく、独自のスクリムを持つ独立したレイヤーであること。次に、キャラクターのレイヤーがプレートから完全に分離されていることです（そのため、`kwik book set` はレンダリング料金が発生する前にすべての `@tag` を検証します）。そして、ナレーションは `assets/audios/` 内のファイルであるため、1ページを録り直す際のコストは、ページ全体の再レンダリングではなく、わずか1分間のメーター消費で済みます。

## そのクリップが実際にどのように制作されたのか

このクリップには `kwik` コマンドが含まれていないため、代わりにこのチェーンを紹介します。これは、テンプレートのPythonパイプラインが guaardvark のビデオAPIを制御する仕組みです。これは `video_clip` が置き換えなければならない対象であるだけでなく、その決定事項のうち3つが直感に反するものであるため、一読の価値があります。

**2つの作成済みソースと、それ以外はすべて派生データです：** `book.fountain`（ストーリー、キャスト）および `book.video.yaml`（モーション、カメラ、タイミング、分数によるスプライト配置、キーイング契約）。

| step | 機能について |
| --- | --- |
| `kwik script run video_stories --chroma` | writes `video/requests/<shot>.json` (a ready-to-POST body), and builds `video/frames/<shot>.png`: **the approved cast sprite**, keyed, pasted onto a flat `#00B140` canvas at the authored fractions |
| `kwik script run render_local --shot <id> --promote` | POSTs that body to `/api/batch-video/generate/image`, polls `/api/batch-video/status/<batch>`, copies the result to `out/<slug>/raw/<stamp>_<shot>.mp4` |
| → `clip.mp4` | `--promote` を使用するとテイクが再度コピーされます。**`clip.mp4` は選択したテイクとバイト単位で同一（同じmd5）である**ため、マスターが再エンコードされることはありません。 |
| `kwik script run chroma_key probe` | purity gate：`#00B140` に対して 0.9 をクリアできないテイクは、決して昇格（プロモート）されません。 |
| `kwik script run to_ogv` | `plugin.movie` 用に `clip.ogv` をエンコードします。Theora、`yuv420p`、`-ac 2` を使用し、mp4 マスターはフルキャンバスのまま、測定されたキャラクターボックスに合わせてクロップします。 |
| `kwik script run video_stories --app` | emits `Solar2D/App/<book>-video/` with the chroma settings on the layer |

残しておく価値のある3つの決定事項：

- **アイデンティティはキーフレームではなく、スプライトに紐付けられています。** リファレンスフレームは、すでにキーフレームの設定と配置が完了した状態でブックに同梱されているキャストスプライトであるため、モデルがキャラクターをゼロから作り直す必要はありません。
- **配信プロファイルはレンダリングプロファイルとは異なります。** リクエストボディでは `wan22-5b` を 1280×720 / 121 フレーム / 30 ステップで指定していますが、このモデルは Metal 環境下では黒い画面やノイズを返します。そのため、ローカル実行時には `wan22-14b-i2v` を使用して **512×288, 25 フレーム, 16 fps, 4 ステップ** に上書きされます。MPS 環境では、クリップ1つあたり約 **110 秒** かかります。スクリプトは同一でプロファイルが2種類存在することになり、生成されたファイルにはどちらのプロファイルが実行されたかがラベルとして記載されます。
- **The evidence is a file.** `out/<slug>/chroma.json` and `meta.json` carry the batch id, the render block, the reference frame, the keying parameters and the key purity — which is how the page above can state `#00B140`, 1.6 s and purity 1.000 instead of describing them.

今日は `kwik` は一切使いません。`video_clip` が導入されると（1秒あたり5クレジット、最大15秒）、チェーンは一つのコマンドになり、これら2つのJSONファイルはガイドですでに約束されているレシートへと変わります。
