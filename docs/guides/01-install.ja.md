---
title: "インストール"
description: インストールが必要なもの、作業時間、そして何もインストールせずに利用する方法
order: 1
audience: author
status: decided (D14, D18) — not built
updated: 2026-12-04
translation: machine
translated_model: gemma4:26b-mlx
source_hash: 8e23a059f2835bd7
translated_at: "2026-12-16"
---

# Install

> `kwik setup` および `kwik doctor` は D14 / `media-requirements.md` §1b (`REX.3`–`REX.7`) で規定されていますが、現時点ではまだ実装されていません。これらがリリースされるまでの間、ローカルのバックエンドは [Guaardvark 自身の指示](https://github.com/guaardvark) に従って手動でインストールする必要があります。なお、クラウド側での作業は一切不要です。このページは、コマンドが満たすべき仕様を定義しています。

## Requirements

リストは非常に短いものです。予想よりもずっと短くなっています。**クラウド経由のパスでは、ここにあるものは一切必要ありません** — ローカル生成を行うマシンや、ソフトウェアに含まれない外部ツールについては、代わりに [00 — Your machine](00-env.md) をご確認ください。そのため、このページには `kwik` がインストールし、配置する項目のみを記載しています。

| what | 〜に必要です | notes |
| --- | --- | --- |
| **`kwik`** | すべてのファイルとコード | 約10 MBのGoバイナリ1つ。macOSおよびLinuxに対応しています。Windowsの場合はLinux版を使用し、**WSL内**で実行してください（[Your machine](00-env.md#on-windows-both-halves-are-wsl2)）。 |
| **Solar2D シミュレーター** | 絵本を遊び、作り上げる | **[solar2d.com](https://solar2d.com/#download) からのダウンロード** — `kwik` はファイルを探すだけで、インストールは行いません |
| **A GPU** | ローカルでの生成のみ | CUDAまたはApple-Silicon MPSを使用します。クラウドでは不要です — サイズの詳細は[Machine spec](00-env.md#machine-spec)をご確認ください。 |
| **Disk** | ローカルでの生成のみ | セットアップメニューの選択に応じて、12～41 GBのモデルウェイトが使用されます。選択を確定するまで、ダウンロードは開始されません。 |
| **Adobe Photoshop** (2022+) | ページ画像をすべて手作業で調整した後、Exporterパネルを実行します | **必須ではありませんが、推奨されます。** **Kwik Exporter** パネルを実行できる唯一のアプリケーションです。詳細は [Photoshop](00-env.md#photoshop-recommended-not-required) をご覧ください。 |
| **ffmpeg** | `kwik record` を使用して、クリップを `ogv` 形式でエンコードする | `kwik` および各画像ステップには一切不要です。`ogv` エンコーダーには libtheora を組み込んでビルドする必要がありますが、標準の Homebrew 版 `ffmpeg` は対応していません。詳細は [ffmpeg](00-env.md#ffmpeg-installed-where-you-use-it) を参照してください。 |
| **Python 3** + `psd-tools`, `pillow`, `pyyaml`, `numpy` | `kwik psd new`、`kwik icon` — PSDとアイコンセットの作成 | **ブックのビルド、レンダリング、または実行に必要ありません。** `kwik setup` を実行すると、専用の venv（`~/.kwik/venv`）に環境を構築するオプションが表示され、システムの Python に影響を与えることはありません。詳細は [the toolchain](00-env.md#the-toolchain-kwik-setup-asks-about) をご覧ください。 |
| Node、Docker、コンパイラ | **nothing** | 無料版では、これらは一切必要ありません。 |

ローカルのバックエンドは **Guaardvark** です。これは ComfyUI をプラグインとして起動し、オーディオツールをホストします。ComfyUI を別途インストールする必要はありません。インストールが必要なのはアップストリーム側です。Kwik がフォークを維持しているのには理由があり、その詳細は [04 — The local backend](04-local-backend.md#the-local-backend) で説明されています。どちらも必須ではありません。

**Kwik Cloudは必須ではなく、インストールする必要もありません。** これはオプションの有料製品です。クレジットと、それを識別するためのライセンスキーはKwik Cloudに紐付いており、クラウドにレンダリングを依頼する際に読み取り専用として使用されます。なお、上記の手順において、アカウントやキー、ネットワーク接続は一切必要ありません。[03 — The cloud](03-cloud.md)

## 短縮版

2つの要素が存在しますが、これらは互いに独立しています。

|  | インストール方法 | ダウンロード | お支払い |
| --- | --- | --- | --- |
| **クラウド限定** | `kwik` (~10 MB、バイナリ1つ) | nothing | ジョブごとのクレジット |
| **ローカルバックエンド** | `kwik` + guaardvark (+ ComfyUI) | モデルのウェイト（用途に合わせて選択可能：12–41 GB） | 永遠に、何もない |

**「何もインストールしない」という選択もサポートされています。** `kwik setup` のデフォルト設定は、*何もインストールしない — クラウドのみ* です。この場合、クラウドクレジットとネットワーク接続が必要になります。すべてのメディアツールはクラウド上で実行され、その都度クレジットを消費します。これらのクレジットを識別するためのキーは Kwik Cloud のビジネスモデルによるものであり、ソフトウェアの必須要件ではありません。

ローカル環境またはクラウド上のすべてのツールについて、そのコストとビルドの要否をまとめています：[07 — What runs where](07-what-runs-where.md)。このページでは、ソフトウェアのセットアップ方法についてのみ説明します。

## What `kwik` needs

|  |  |
| --- | --- |
| OS | macOS (Intel または Apple Silicon), Linux; Windows 11 (WSL経由) — PowerShell および `cmd.exe` はサポート対象外のターミナルです。また、シミュレーターは **Windows** 版が使用されます ([Your machine](00-env.md#on-windows-both-halves-are-wsl2)) |
| Runtime | なし — `kwik` は独自の Lua を実行する単一の Go バイナリです |
| こちらも必要です | the **Solar2D Simulator** (the app your book plays in) — a separate download from [solar2d.com](https://solar2d.com/#download); `kwik` finds it in this order: `--solar2d <path>` → `KWIK_SOLAR2D_PATH` → the path remembered in `.kwik/project.json` → the platform default |
| ブックの実行には不要です | Python、Node、Docker、コンパイラ、そしてGPUが必要です。なお、Pythonは `kwik psd new` と `kwik icon` でのみ使用されますが、これらは `kwik setup` を実行することで専用のvenv内にインストールできます。 |

`kwik doctor` は現在の状態を報告し、`kwik doctor --json` はスクリプトやエージェント向けにその情報を報告します。

## ローカルのバックエンド（任意）

ローカルのバックエンドは **Guaardvark** です。これは **ComfyUI** をプラグインとして起動し、オーディオツールをホストします。`biscuit-comes-home` 内のすべての素材は、このツールによって生成されました。

### インストール対象と手順

インストールメニューでは説明されていないため、こちらで回答します。`kwik` 自体を除き、以下のものはユーザーによってインストールされるものではありません。

| component | インストール元 | from | notes |
| --- | --- | --- | --- |
| `kwik` | **you** | 単一のバイナリ、約10 MB | ダウンロードして、ご自身で配置する唯一のアイテムです |
| **Solar2D シミュレーター** | **you** | [solar2d.com/#download](https://solar2d.com/#download) | エンジンとシミュレーターについて：`kwik run` がそれらを自動的に特定しますが、`kwik` がこれらをバンドルしたりダウンロードしたりすることはありません。 |
| Kwik **plugin** モジュール | **`kwik new`** | プラグインのリリースをプロジェクトにダウンロードしました | 秒。さらに `--no-exporter` を指定すると、約25 MBの `.ccx` ファイルもスキップされます。 |
| **Adobe Photoshop** (2022+) — Exporterパネルをホスト | お客様、またはデザイナーの方がご希望される場合にのみご利用いただけます | adobe.com | インストールは不要で、必須でもありません。また `kwik` から検出されることもありません。このパネルには Photoshop `23.0.0` 以降が必要ですが、`kwik` はそれらがなくても動作します — [00 — Your machine](00-env.md#photoshop-recommended-not-required) |
| **ffmpeg / ffprobe** | オプションを選択した後、**`kwik setup`** を実行します | `brew install ffmpeg-full`、`apt install ffmpeg`、またはベンダー提供のビルド | 実行はされず、root権限が必要な場所に書き込まれます。`kwik` でこれが必要になるのは、`kwik record`、アセットレポート、および `ogv` の場合のみです。 — [00 — Your machine](00-env.md#the-toolchain-kwik-setup-asks-about) |
| **Python 3** + `psd-tools pillow pyyaml numpy` | **`kwik setup`**, into `~/.kwik/venv` | PyPI | `kwik psd new` および `kwik icon` の場合のみ適用されます。システムインタープリタには一切影響を与えません — [00 — Your machine](00-env.md#the-toolchain-kwik-setup-asks-about) |
| **ImageMagick** | **never** | — | すべての画像ステップは `kwik` 自体で行われ、`kwik icon` は直接 `.ico` ファイルを書き出します。 |
| **Guaardvark** | **`kwik setup`** (`--native` or `--docker`) | **[Kwik-Dev/guaardvark](https://github.com/Kwik-Dev/guaardvark), branch `cloud-plus`**（特定のコミットにピン留め） | バックエンドのKwikは、その動作を確認するために構築・テストされています。`kwik` が独自のコピーを実行することはありません。 |
| **ComfyUI** — インストールされていない場合 | **`kwik setup`** — Guaardvark独自の依存関係として | アップストリームの `requirements`/compose | Guaardvarkと*併用*してインストールすることは避けてください。Guaardvarkはこれをプラグインとして起動し、その`models/`ディレクトリがclipウェイトの保存先となるためです。 |
| ComfyUI は既に実行されています | Kwikが認識する前に、あなた自身で | 独自のインストール、独自のパスまたはポート | **検出された設定をそのまま使用します。** `kwik` は、モデルの複製を作成したり、移動や再インデックスを行ったり、カスタムノードを追加したりすることはありません。また、ユーザーの指示がない限り、モデルを再起動することもありません。`kwik doctor --json` はコミットとポートを記録するため、原因不明のトラブルではなく、バージョンの不一致を明確に特定できます。 |
| モデルの重み | メニューを選択した後、**`kwik setup`** を実行します | Hugging Faceからキャッシュ（`KWIK_MODEL_DIR`、`HF_HOME`、ComfyUIの`models/`）へ | ダウンロードが開始される前に、サイズが表示されます。 |
| Python, Docker, `nvidia-container-toolkit` | **never** | — | `--native` は独自の venv を作成します。`--docker` は Docker を*検知*し、インストールを実行する代わりにインストール用のブロックを表示します。Python 版の `kwik` がインストールするのは、独自の `~/.kwik/venv` です。 |

`kwik setup` の後半部分は、リファレンスマニュアルに専用のページがあります。そこでは、4つのツール、各プローブのチェック内容、3つの回答とそれによって実行されるもの、非対話型フラグと終了コード、そして ComfyUI が *存在しない* 場所について説明しています：[The toolchain kwik setup asks about](https://kwiksher.com/cloud-sandbox/reference/oss/toolchain/)。

メニューを読む前に、知っておくべき2つの重要な事項があります：

- **`kwik setup --native`** is `venv + Guaardvark + ComfyUI as its plugin`, bound to `127.0.0.1`. It does not install a second backend, and it does not install ComfyUI separately — Guaardvark owns it.
- **`kwik setup --docker`** は、コミットによって固定されたフォーク独自の `docker-compose.yml` と `docker-compose.gpu.yml` を使用します。これらと乖離するような、独自のサードパーティ製スタックは存在しません。
- すでに ComfyUI をお使いの場合でも、問題なく動作します。まず検出プロセスが行われます。指定されたポートやパス、あるいは既に起動している ComfyUI があれば、そのまま使用されます。ComfyUI が見つからない場合にのみ、セットアップによって用意されます。これは、お客様がモデルやカスタムノードを管理している、お客様自身のインストール環境です。ルールは「使用する」ことであり、「取り込む」ことではありません。複製を作ったり、モデルを移行したり、ノードを再インストールしたりする必要はありません。Kwik が記録するのはコミットとポートのみです。「ベンチマークと完全に同一のバイト列である」という主張は、両者が同じ ComfyUI を指している場合にのみ成立するためです。

**`kwik setup` が Kwik のフォーク版をインストールするのは、意図的な仕様です。** バックエンドは **`cloud-plus`** ブランチ上の [Kwik-Dev/guaardvark](https://github.com/Kwik-Dev/guaardvark) にあります。これは、アップストリームの Guaardvark からクラウドチャットプロバイダーを削除し、さらにこのフォーク独自の作業を加えたものです。`kwik` の開発とテストは、アップストリームではなくこのフォークに対して行われているため、ピン留めされているのはそのブランチ上のコミットです。[upstream](https://github.com/guaardvark/guaardvark) をインストールした場合は、見慣れた状態になり一部のツールでは動作するかもしれませんが、それは正しいピンではありません。`kwik doctor --json` を実行すれば、検出されたコミットとブランチが表示されるため、不一致が起きても原因不明にはなりません。[04 — ローカルのバックエンド](04-local-backend.md#the-local-backend) では、フォークがアップストリームより遅れた場合に何が起こるかを含め、その理由について詳しく説明しています。

> **未実装です。** `kwik setup` および `kwik doctor` が指定されていますが（D14、`media-requirements.md` §1b、REX.3–REX.7）、まだ実装されていません。これらがリリースされるまでは、最初の2行を除き、すべて手作業で行う必要があります。つまり、guaardvark は独自の指示に従い、ComfyUI はそれを用いて操作します。

`kwik setup` は、質問に回答するまでインストールを開始せず、1つの質問を表示します。

```
  Local backend — what should generation use? (nothing downloads until you pick)

  ▸ 1  no local models — cloud generation     0 GB    (needs cloud credits)
    2  page art only         Z-Image Turbo     ~12 GB   (recommended for local use)
    3  art + narration       + Kokoro          ~13 GB
    4  art + narration + music  + ACE-Step     ~27 GB
    5  everything            + a video model   ~41 GB
```

The gigabytes are **model weights only**. `kwik` itself, the CC0 sound library and every files-and-code step above are a few megabytes and are installed regardless — option 1 removes *models*, not features. With option 1 you still get, offline and free:

| オプション1でも引き続き動作します | モデルが必要なため、オプション1ではクラウドへ送信します。 |
| --- | --- |
| `kwik new` / `book` / `page` / `layer` / `asset check` / `run` | ページアート — 2 クレジット |
| **Lanczosアップスケール**、ブリードクロップ、レイヤーごとのPNG出力 | ローカルのGuaardvarkアップスケーラー（機能ではなく、品質オプションとして提供） |
| `page.psd`、出力されたLua、およびmd5ゲート | ナレーション — 1クレジット / 開始分 |
| `ogv` エンコード（モデルではなく、libtheora を含む ffmpeg が必要です） | ミュージックベッド — 1クレジット / 開始ごとに最小消費 |
| **CC0効果音ライブラリ**、および `kwik sfx` | 生成されたSFX（v1ではローカルのみ — オプション1では使用せず、ライブラリを使用してください） |
| 独自のホストに公開する | クリップ、Cast LoRAトレーニング |

つまり、**オプション1は「クラウドで生成し、ローカルで組み立てる」**ということであり、「クラウドのみ」ではありません。

コマンドが遵守すべきルール：

- **プログラムとウェイトは個別に決定できます。** `kwik setup --native --with none` を実行すると、アプリのみがインストールされ、モデルはダウンロードされません。`--with art` を付けると、モデルが追加されます。
- **ファイルサイズとダウンロード時間が表示されるまで、ダウンロードは開始されません。** 20 GBものデータが何も表示されずにダウンロードされる状態は、身に覚えのない決済が行われるのと同等の重大なバグです。
- **既存のインストール環境が使用されており、複製や継承は行われません。** `kwik setup` が追加を提案する前に、`kwik doctor` が検出された内容（Guaardvark、ComfyUI、それらのコミット、ポート）を報告します。
- **`sudo` は一切不要です。** `kwik setup --docker` は Docker と nvidia-container-toolkit を検出し、どちらかが不足している場合は、使用している OS に合わせた正確なインストール手順を表示して終了（exit 1）します。`--print-install` を実行すると同じ手順が表示されるため、表示された内容をそのまま貼り付けるだけで、テスト環境と同じ構成を再現できます。この一貫した手順はツールチェーン全体にも適用されますが、一つだけ違いがあります。権限を必要としないインストールの場合は、setup が実行を提案します（[00 — Your machine](00-env.md#the-toolchain-kwik-setup-asks-about)）。
- **`--cloud-only`** は、何もインストールしない非対話型のオプションです。制限の厳しい環境において、`KWIK_NO_DOWNLOADS=1` を使用すると、プロンプトを表示せずにエラーとなります。
- **`kwik setup --remove`** は、確認プロセスを経てからサービスの停止とキャッシュの削除を実行します。プロジェクトや学習済みの LoRA が削除されることはありません。

### Docker

| host | コンテナ内のGPU | メディア制作に対応 |
| --- | --- | --- |
| Linux + `nvidia-container-toolkit` | yes | ✅ |
| Windows + WSL2 + `nvidia-container-toolkit` | yes | ✅ |
| macOS (Intel または Apple Silicon) | **不可** — DockerではMetalを使用できません | ❌ ネイティブのインストールを使用してください |

`kwik setup --docker` は、コミットによって固定された **Guaardvark 独自**の compose スタック（`docker-compose.yml` + `docker-compose.gpu.yml`）を実行します。これは、アップストリームから乖離していくような第4のスタックではありません。

## モデルが見つからない状態は、インストールの失敗を意味するものではありません。

何もインストールしていない状態ではこのように表示されますが、これは正常な動作です。

```
$ kwik doctor
  art       no local model (12 GB) — cloud: 2 credits/image
  narration no local model (1 GB)  — cloud: 1 credit/started min
  music     no local model (14 GB) — cloud: 1 credit/started min
  clips     no local model (14 GB) — cloud: 5 credits/second
  tools     ffmpeg ✗ (record, ogv)  python3 3.12.4 ✓  psd-tools ✗ (kwik psd)
  local     lanczos upscale ✓  build ✓  psd ✓  ogv ✓  sfx library ✓
  cloud     signed in, 30 credits

$ kwik render --page p1
  no local model for images → cloud, 2 credits each · 30 available · continue? [y/N]
```

`--auto`（デフォルト）は、バックエンドが正常で、そのデバイス上でツールを実行できる場合はローカルを優先します。その際、どのエグゼキューターが選択されたかと、その理由が表示されます。**勝手に費用が発生することはありません**。クラウドへの切り替えには、ライセンスキーと表示された価格、およびユーザーの確認が必要になります。一方、ローカルへの切り替えは無料であるため、事前の確認は不要です。

## バックエンドが満たすべき要件

|  |  |
| --- | --- |
| ループバックのみ | Guaardvarkは`127.0.0.1`にバインドされます。マルチテナント認証は備わっていないため、外部に公開しないでください。 |
| ランタイムのダウンロードは不要です | レンダーがモデルや音声をフェッチすることはありません。インストール時のみ実行されます。 |
| バージョン履歴 | `kwik doctor --json` は、Guaardvark のバージョン、ComfyUI のコミット、torch、diffusers、およびモデル ID を報告します。これらはクラウドのレシートと同じフィールドであるため、「同一のバイト」であるかどうかを確認することが可能です。 |
| provenance | すべてのアーティファクトには、その生成元となったデバイスが記録されています：`mps/dev`, `cuda/local`, `ada24/bench`, `neon/deployed` |

## Uninstalling

このページは追加した項目のリストであるため、アンインストールは削除する項目のリストとなります。目に見えない場所に何かがインストールされることはありません。以下の2つのルールにご注意ください。**`kwik setup` によるアンインストールは、`kwik setup` でインストールしたもののみが対象となります**（ご自身でインストールしたツールやモデルはそのまま保持されます）。また、**削除を行う前に必ずサービスを停止してください**。実行中の Guaardvark がファイルを掴んだまま（オープンにしたまま）の状態になります。

まず最初にこれを行ってください。これは `kwik` が提供できる唯一の機能です。

```bash
kwik setup --stop        # stop Guaardvark and its ComfyUI plugin
kwik setup --remove      # after you confirm: delete the model cache kwik downloaded
```

`--remove` を使用しても、プロジェクト、学習済み LoRA、インストール済みの ffmpeg、または実行済みの ComfyUI が削除されることはありません。残りのファイルは手動で削除してください。

| what | 場所はこちらです | 削除方法 |
| --- | --- | --- |
| モデルの重み | `kwik setup` が選択したキャッシュ (`KWIK_MODEL_DIR`、`HF_HOME`、ComfyUI の `models/`) | `kwik setup --remove` を実行してください。ご自身の ComfyUI にダウンロードしたウェイトはご自身の所有物ですので、ローカルのディレクトリから削除してください。 |
| Pythonパッケージ | `~/.kwik/venv` — kwik がインストールする唯一の Python 環境です | `rm -rf ~/.kwik/venv` |
| Dockerでのguaardvark | フォーク独自のComposeスタック | そのディレクトリで `docker compose down -v` を実行してください。`-v` オプションによってボリュームが削除されます。 |
| ffmpeg, ffprobe, python3 | パッケージマネージャー、およびインストール先 | `brew uninstall ffmpeg-full`, `sudo apt remove ffmpeg`, `winget uninstall ...`. `kwik` does not uninstall these, because it did not install them |
| エクスポートパネル | 各プロジェクト内の `UXP/` | `UXP/` を削除するか、Photoshop のプラグインマネージャーから **Kwik Exporter** を削除してください。これはシステムへのインストールではなく、パネルとしてインストールされています。 |
| クラウドキー | `cloud.json` — `~/Library/Application Support/kwik/cloud.json` (macOS) または `~/.config/kwik/cloud.json` (Linux, Windows; `KWIK_HOME` を指定するとそのディレクトリが優先されます) ([03 — The cloud](03-cloud.md#where-it-is-stored)) | `kwik cloud logout` を実行するか、そのファイルを削除してください |
| Solar2D シミュレーター | [solar2d.com](https://solar2d.com/#download) からのダウンロード | アプリケーションを削除してください。`kwik` はインストールしていません。 |
| あなたのブック | プロジェクトディレクトリ | `rm -rf` で削除してください。`.kwik/` を含め、プロジェクトが所有するすべてのデータはそのディレクトリ内に格納されています。 |
| `kwik` itself | 配置した場所のどこでも | `rm $(command -v kwik)` |

アンインストーラーを実行する必要も、事後のクリーンアップも一切不要です。`kwik` はデーモンを起動せず、ログイン項目も追加しません。プロジェクトのレジストリも保持せず、書き込みを行うのは `~/.kwik` とプロジェクト独自の `.kwik/` ディレクトリ内のみです。作成されるプロセスの中で、永続的に実行されるのは Guaardvark と ComfyUI だけです。

インストールの途中で中断された状態は、必ずしも「壊れた」状態を意味するわけではありません。それは、このページを読み始めた時点と同じ状態です。`kwik doctor` を実行すれば、どのツールやモデルが不足しているのか、また、それらがなくてもどのコマンドが引き続き動作するのかを正確に確認できます。

