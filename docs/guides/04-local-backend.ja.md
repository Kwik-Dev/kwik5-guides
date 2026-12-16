---
title: ローカルのバックエンド
description: ローカル環境（ネイティブまたはDocker）でのGuaardvark + ComfyUIの実行、および各デバイスの対応能力について
order: 4
audience: power user
status: backend exists upstream; the `kwik` integration is decided, not built
updated: 2026-11-13
translation: machine
translated_model: gemma4:26b-mlx
source_hash: ee2778216e88c7b2
translated_at: "2026-12-16"
---

# ローカルのバックエンド

Kwikのローカルバックエンドは**[Kwik-Dev/guaardvark](https://github.com/Kwik-Dev/guaardvark)**、ブランチは**`cloud-plus`**です。これは、アップストリームのGuaardvarkからクラウドチャットプロバイダーを削除し、フォーク独自の作業を加えたものです。`kwik setup`でインストールされるのはこのバージョンであり、`kwik`の開発およびテストもこれに基づいて行われています。これはオプションではなく、デフォルトの構成です。GuaardvarkはMITライセンスで、`biscuit-comes-home`内のすべての資産を生成しており、レンダリングが必要な際にはプラグインとして**ComfyUI**を起動します。

**Upstreamは、本製品の核となるソースです。** [guaardvark/guaardvark](https://github.com/guaardvark/guaardvark)はオリジナルのプロジェクトであり、その作者による成果物です。フォーク版の`main`は`upstream/main`をそのままミラーリングしているため、このページに記載されているすべての機能（キャスト、LoRAs、ComfyUI、オーディオツール、アップスケーリングプラグイン）はUpstreamの機能であり、Albenze, Inc.およびそのコントリビューター（MIT）に帰属します。このフォーク版で追加されているのは、Upstreamが意図的に削除したクラウドチャットプロバイダーと、その開発の系譜です。

**注意点：** `cloud-plus` はアップストリームを追跡していますが、定期的に遅延が発生します。アップストリームの開発スピードは非常に速いため、フォークのコミットが最新の状態から大幅に遅れていることが随時発生します。`kwik doctor --json` を実行すると、検出されたブランチとコミットが報告されます。2台のマシンを比較する際は、この報告結果が唯一の正確な指標となります。互換性の主張がどこまでをカバーしているかについては、[05 — Media specs](05-media-specs.md) をご確認ください。もしアップストリームを自身でインストールした場合は、見た目は同じでも不一致として報告されることがあります。

事前の準備は一切不要です。ローカルのバックエンドを使用しないため、すべてのメディアツールはクラウド上で動作し、クレジットを消費します ([03 — The cloud](03-cloud.md))。

## 対応環境

利用可能な機能、コスト、および実装状況については、[07 — What runs where](07-what-runs-where.md) をご確認ください。以下の表は、ローカル環境に特化した情報です。**このマシンがどの順番で何を選択するか**、そしてその結果をどこまで信頼できるかを示しています。

| tool | デバイスの順序 | 誠実なラベル |
| --- | --- | --- |
| art (`cast_render`) | CUDA → MPS → CPU | あらゆる環境で動作します。24 GBのグラフィックボードは、ノートPCの約10倍の性能を誇ります。 |
| narration (`tts_speak`) | CPU対応 | あらゆる環境で動作し、最も低コストな呼び出し方法です。 |
| music (`music_bed`) | CUDA → MPS → CPU | MPSは動作しますが、CPUは低速です。 |
| clips (`video_clip`) | ComfyUIでの推奨設定 | ローカル環境では小さなキャンバスを扱えますが、長いクリップには48 GBのメモリが必要です。 |
| キャストのトレーニング | CUDA | 大きなカードで数分間経過するのは、まさにラップトップが避けるべき挙動です (D12) |
| upscale | CUDA (guaardvark plugin) | 輪郭の鮮明さを、Lanczosよりも向上させます |
| 効果音 | `AUDIO_FOUNDRY_SAO_MPS=1` を設定することで、CUDA（Stable Audio Open、最大47秒）または MPS を使用できます | **その機能は実際に利用可能です。** *デフォルト*の状態ではCC0ライブラリが使用されますが、生成機能は明示的なオプトインによって有効になります。 |

`kwik doctor` は、実行できない理由とともに、**お客様の環境に合わせた**情報をこのテーブルに表示します。静的なリストは情報が古くなってしまうため、あえて採用していません。機能が利用可能であるという誤った情報によって、作業が中断されるのを防ぐためです。

## 現在のプロジェクトがバックエンドに到達する仕組み

**Not through `kwik` yet.** Nothing in the CLI talks to the backend: `kwik render --local` is spec'd and not built, and `kwik setup` installs the four outside tools (`ffmpeg`, `ffprobe`, `python3`, `iconutil`), not Guaardvark. What is real today is **four pipeline scripts inside `kwik`** — D19 moved them out of the project; the template ships no `Scripts/` — and they call the backend's HTTP API on this machine as `kwik script run <name>`. The endpoints below do not change.

| script | レンダリング内容 | 〜について解説 |
| --- | --- | --- |
| `kwik script run render_pages <page>…` | `page.model.md` からのページの背景アート | Guaardvark `POST /api/batch-image/generate/prompts` + `/api/batch-image/status/<id>` |
| `kwik script run render_local --page <slug>` | ローカルのMPSプロファイルにおける、1ページあたりのクリップ数 | Guaardvark `POST /api/batch-video/generate/{image,text}` + `/api/batch-video/status/<id>` |
| `kwik script run upscale_plates` | バックエンドのアップスケーラーを通したブリードプレート | Guaardvarkのアップスケール用プラグイン（`--server`による上書き） |
| `kwik script run render_audio` | narration | 別のポートを使用する**オーディオサービス** |

ワークフローは以下の通りです。Simulatorがbookを実行し、`kwik`がプロジェクト、PSD、およびLuaを管理します。そして、**生成プロセスはパイプラインスクリプトが管理します**。この役割分担があるため、ローカルで一度もレンダリングを行ったことがない環境であっても、`kwik doctor`の結果が正常（green）になるのです。

**Where the backend answers.** It binds loopback only, and the port depends on the platform: `5055` on macOS (AirPlay Receiver owns `5000`) and `5000` elsewhere. The art and clip scripts default to `http://127.0.0.1:5055` and take `GUAARDVARK_SERVER` as an override:

```bash
GUAARDVARK_SERVER=http://127.0.0.1:5000 kwik script run render_pages p4
```

ナレーションはそのポートを**通りません**。`kwik script run render_audio` は `8206` ポート（`AUDIO_FOUNDRY` で上書き可能）のオーディオサービスと通信します。これは Kwik Plugin の guaardvark が起動するサービスですが、プロセスツリーは同じものの、使用するソケットは異なります。

ドライランを実行すると、実際にコストが発生する前にリクエスト内容が表示されます。これは、スクリプトにおいてCLIの「先に価格を表示する」というルールに最も近い動作です。

```bash
kwik script run render_pages p4 --dry-run
kwik script run render_local --list
```

`kwik render --local` がリリースされると（D14、`07 — What runs where`）、最初の3行が1つのコマンドにまとめられます。D19では、中間形式はプロジェクト内のファイルではなく、すでに `kwik` の呼び出し（`kwik script run`）になっています。

## ネイティブ環境 vs Docker

|  | native | Docker |
| --- | --- | --- |
| macOS (Apple Silicon) | ✅唯一のGPUパス (Metal/MPS) | ❌ DockerはMetalをパススルーできないため、コンテナはCPUのみの動作となります |
| macOS (Intel) | ✅ CPUで動作可能（低速） | ❌ same |
| Linux + NVIDIA | ✅ | ✅ with `nvidia-container-toolkit` |
| Windows + WSL2 | ✅ | ✅ with `nvidia-container-toolkit` |

Dockerパスは、コミットによって固定された **Guaardvark独自の** `docker-compose.yml` と `docker-compose.gpu.yml` を実行します。これは、構成が乖離していくような並行スタックではありません。

プラットフォームおよびワークロードごとの、必要なRAM、VRAM、ディスク容量について説明します。これには、デフォルト設定では最小要件を下回る設定となっているWSL2のメモリ割り当て分も含まれます：[00 — Your machine](00-env.md#machine-spec)

## ワーカーはアプリではありません

クラウドワーカーは、コードを再実装するのではなく、guaardvarkのコードをラップする仕組みになっています。サーバーレスワーカーにはアプリが存在しないため、そこでは4つのアプリレベルの動作が無効化されています。

| override | why |
| --- | --- |
| GPUオーケストレーターをオフにする | HTTP経由でメインのバックエンドにVRAMを要求しますが、対応するバックエンドは存在しません。 |
| 登録オフ | このプラグインは、生成されたすべてのファイルをドキュメントとしてアプリにPOSTします。 |
| 非同期ジョブをオフにする | 1回の呼び出しにつき1つのジョブを実行します。バックグラウンドキューおよび保持機能はアプリの機能です。 |
| コマンドのタイムアウト：300秒以上 | ACE-Step デーモンのウォッチドッグは30秒間の無音でプロセスを終了させますが、240秒のベッドアウトであればこれを回避できます。 |

これは些細な問題ではありません。これらがそのまま残っていると、失敗した際にモデルのバグのように見えてしまいます。

## ローカルバックエンドが絶対にやってはいけないこと

- ループバック以外のあらゆるものにバインド可能です。guaardvarkにはマルチテナント認証がないため、`kwik`でこれを開いたりトンネルしたりすることはできません。ただし、BYOCパス（`nodes`テーブル、D11に登録されたトークンによる制限付きトンネル）は意図的な例外として扱われます。
- **作業中のダウンロードについて** モデルや音声はインストール時に取得されます。レンダリングの途中でダウンロードが行われることはありません。
- **ワークフローをコントラクトとして公開します。** ComfyUIはローカルバックエンドの実装詳細に過ぎません。ジョブのエンベロープにグラフが含まれることはなく、クラウドからのレスポンスでグラフ名を指定することもありません。

## データの出所を明確にすることで、誤った番号による混乱を防ぎます

すべてのアーティファクトには、そのソース（出所）が記録されています。

| label | means |
| --- | --- |
| `mps/dev` | このMac上での開発者によるレンダリング — それはコードパスの検証であり、**結果の同一性**や**ベンチマークの数値**を示すものではありません。 |
| `cuda/local` | NVIDIA製グラフィックカード上のローカルバックエンド |
| `ada24/bench` | コストモデルのキャリブレーションに使用された24 GBのベンチマーク |
| `neon/deployed` | 実際のサービス |

MPSでは「ベンチマークと同じPNGハッシュ」を満たすことはできません。CUDAは異なるGPU間でのバイト単位の同一性を保証していないため、本プロジェクトにおける互換性は同一クラスのGPU間のみに限定されます。
