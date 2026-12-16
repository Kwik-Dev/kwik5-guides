---
title: お使いの環境
description: ローカル生成に必要な環境（RAM、VRAM、ディスク容量、対応プラットフォーム）と、Kwikが呼び出す4つの外部ツールについて
order: 0
audience: author
status: hardware numbers are the backend's, not ours; kwik setup is decided (D14, REX.3c) — not built
updated: 2026-12-04
translation: machine
translated_model: gemma4:26b-mlx
source_hash: 64df3edc94730d7e
translated_at: "2026-12-16"
---

# お使いの環境

**Kwik Cloudを使用するために、このページの情報を入力する必要はありません。** クラウド上のパスにはマシン仕様は含まれていません。`kwik`は単一のバイナリであり、プロジェクトはテキストとPNGで構成され、すべてのメディア処理は別の場所で行われます。インストールについては [01 — Install](01-install.md) をご覧ください。

このページでは、アート、ナレーション、音楽、そしてクリップ自体を生成するマシン、および `kwik` が外部から呼び出すもののうち、ソフトウェアには含まれない4つの外部ツールについて説明します。

## ローカル環境での生成を行わない場合の最小スペック

下限として記載されている32 GB / 16 GB-VRAMという数値は、Kwikの要件では**ありません**。これは、21 GBの画像モデルを実行するマシンにおいて、ローカルのバックエンドが強制する仕様です。すべてのメディアステップがクラウドジョブとして実行される場合はこれらは一切適用されず、実質的な最小要件は「Goバイナリを実行してウィンドウを開く」ための条件となります。

|  | minimum | なぜそれが物語のすべてなのか |
| --- | --- | --- |
| システムRAM | **4 GB** | `kwik` は約10 MBのバイナリであり、プロジェクトはテキストと PNG で構成されています。Solar2D Simulator は小さな SDL ウィンドウです。モデルのウェイトはロードされません。 |
| **GPU** | **none** | お使いのマシンではステップごとのレンダリングは行われません。CUDA/Metalパスは生成時のみ使用されます。 |
| **disk** | **最大1 GBまで無料** | バイナリ、Solar2D Simulator、そしてブックの1ページ分のページアートのみが含まれます。12〜41 GBというサイズはモデルの重みであり、それらはダウンロードしません。 |
| **display** | ウィンドウモードのデスクトップ全般 | シミュレーターではブックは320×480のサイズで表示され、スケーリングされます。ページのアートは大きなサイズで作成されますが、ここではフルサイズで表示されることはありません。 |

実際の動作環境：64ビット版のMac（IntelまたはApple Silicon、8 GBのM1 Airを含む）、シミュレーターが動作するWindows 10/11搭載マシン、およびLinuxデスクトップ。**Kwikを使用するために、Macに32 GBのメモリやApple Siliconは必須ではありません** — Apple Siliconが必要になるのは「生成」を行う場合のみですが（CPUでの生成にはかなりの忍耐が必要です）、今回のケースではその作業はクラウドが担当します。

この表の行について、知っておくべき2つのポイントがあります：

- **これは強制的な制限ではありません。** ハードウェアの容量が不足している場合にのみ、guaardvark はジョブを拒否します。`kwik new`、`kwik build`、またはシミュレーターについては、拒否する対象が存在しないため、制限されることはありません。これらの数値は、測定されたしきい値ではなく、ローカルパスが実際にロードする内容を示すものであり、これらが表示されるのは `kwik doctor` を実行したときのみです。
- **デフォルトの設定はクラウドのみです。** `kwik setup` ではローカルモデルは提供されず、0 GB ([01 — Install](01-install.md#the-short-version)) の状態で*クラウド生成*が優先されます。以下の仕様は、同じ問いに対するもう一つの回答です。

## 動作環境

The numbers here are not ours: they are the ones the backend itself enforces, from [`guaardvark/docs/HARDWARE.md`](https://github.com/Kwik-Dev/guaardvark/blob/cloud-plus/docs/HARDWARE.md), calibrated on a 16 GB card with a 32 GB machine. `kwik doctor` reports what *your* machine will actually do — a static table goes stale, and a stale capability claim costs an afternoon.

### プラットフォーム別

| platform | ローカルバックエンド | GPUパス | notes |
| --- | --- | --- | --- |
| **macOS, Apple Silicon** | native | **Metal / MPS** | Macが利用できる唯一のGPUパスです。DockerはMetalをコンテナに渡すことができないため、コンテナはCPUのみでの動作となります。 |
| **macOS, Intel** | native | **CPUのみ** | 動作はしますが、速度は遅めです。ローカルでの生成は「最終的な画像出力」としてお考えください。 |
| **Windows 11** | **WSL2** | WSL2環境でのCUDA | どちらの半分についても、ネイティブなWindowsパスは存在しません。GuaardvarkのWindowsサポートはWSL2であり、現在も検証段階にあります。また、`kwik` 自体も**WSL内**で実行されます。プロジェクト本体と**Windows**用シミュレーターはWindows側に留まります。PowerShellや`cmd.exe`はサポートされているターミナルではなく、WSL内のLinuxシミュレーターを使用することもできません。 |
| **Linux** | ネイティブまたはDocker | CUDA (Dockerを使用する場合は `nvidia-container-toolkit` が必要です) | 主要なターゲットであり、すべてのテストが行われる唯一の場所です |

The Simulator runs on all four. `kwik` itself runs on all four — on Windows as the Linux build inside WSL. It is the *backend* that is platform-dependent, and the cloud is the answer when yours is not in the comfortable column.

### Windowsでは、両方の環境がWSL2です

サポートされているWindowsのセットアップは1種類のみで、構成は分割されています。**`kwik` はWSL内**（Linux版）で動作し、**WindowsのSolar2D Simulator** はWSLのターミナルから起動してWindows側で動作します。

- **PowerShellや`cmd.exe`は使用しません。** CLIのコマンドレイヤーおよび、そこから呼び出されるすべてのスクリプトはPOSIX準拠です。WSLのシェルを開き、そこで`kwik`を実行してください。
- **Linux シミュレーターは使用しないでください。** ディストリビューション内のスナップ版や `/opt` にある Solar2D は、異なるイメージパスを経由してレンダリングされ、Photoshop も同梱されていません。また、PSD → book パイプラインのテスト対象となるランタイムでもありません。`kwik` は WSL 上の Windows インストールのみを検索し、デフォルトの場所 (`Program Files (x86)`) を自動で見つけます。インストール先が特殊な場合を除き、パスの指定は不要です。

  ```bash
  export KWIK_SOLAR2D_PATH="/mnt/c/Program Files (x86)/Corona Labs/Corona/Corona Simulator.exe"
  ```

(Windows インストーラーは 32 ビットであるため、`Program Files (x86)` にインストールされます)。そのままの状態では、CLI は `/mnt/c` 配下にある Windows のインストール先のみを検索し、`/snap/bin/solar2d` や `/opt/Corona/…` などは検索しません。
- **Keep the project under `/mnt/c/…`.** The Simulator opens the project through Windows paths, and the exporter writes next to the PSD, so the Windows-side tools and the WSL-side `git` must see one tree. One folder per book, in the profile: `C:\Users\<username>\Documents\Kwik\MyBook` — or `C:\Users\<username>\GitHub\MyBook` if you keep books beside your code. Mind the redirect: on most Windows 11 installs `Documents` is `OneDrive\Documents`, and the sync client will fight the Simulator over PSDs; use `C:\Users\<username>\Kwik` there.

リファレンスマニュアルに完全な仕様が記載されています：[Windows (WSL)](https://kwiksher.com/cloud-sandbox/reference/kwik_cli/windows_wsl/)

### ワークロード別

|  | floor | comfortable | why |
| --- | --- | --- | --- |
| システムRAM | **32 GB** | 64 GB | Z-ImageやKrea 2を使用する場合、ジョブごとに21〜24 GBの常駐メモリが必要ですが、SDXLは約10 GBです。 |
| **NVIDIA VRAM**、ページアートのみ | **8–12 GB** | 16 GB | 8–12 GBのティアでは、SDXLクラスの画像生成、アップスケーリング、および音楽に対応しています。 |
| **NVIDIA VRAM**のすべて | **16 GB** | 20–24 GB | 16 GB未満のクリップは読み込めません。プリフライトの要件として16 GBクラスのグラフィックボードが必要であり、約0.5 GBの余裕（グラース）が求められます。 |
| **disk** | 12–41 GB | 数十GB以上 | セットアップメニューで選択するウェイトについて：ビデオモデル単体で9〜20 GBあります。 |
| **swap** (Linux, WSL2) | 16 GB以上、低スワップネス設定 | — | スパイクが発生した際、デスクトップがフリーズするのではなく、パフォーマンスが低下します。 |

そのテーブルには2つのトラップがあり、どちらも測定済みです。

- **RAM decides, not VRAM.** Z-Image and Krea 2 always run with CPU offload, so their weights live in system memory between stages *even on a 24 GB card*. A 16 GB-RAM machine is refused with `system RAM too low (not VRAM)` no matter what is in the slot, and swap does not count toward the gate.
- **RAMが8 GB未満の場合**、バックエンドは本来のモデルの代わりに、テキストのみの軽量なモデル層をインストールします。インストール自体は成功し、ページもレンダリングされますが、結果はガイドの例とは異なるものになります。

### Macでは「RAM」をユニファイドメモリとして読み替えてください

Apple Siliconには独立したVRAMが存在しません。モデルのウェイトとオフロードされたデータは同じメモリプールに格納されるため、MacにおいてはRAMの容量がより重要になります。guaardvarkがMetal環境で実際に検証したのは、**Z-ImageおよびKrea 2による画像生成と、LoRAトレーニング（低速）**です。プロジェクト自身の声明によれば、Mac上での検証は**完了していません**。Metal経由のComfyUIでは、ファイルとしてレンダリングされないため、動画はクラウドジョブとして扱う必要があります。そのため、Macのスペック数値については「画像は可能だが、動画は未検証」として扱うのが賢明です。

### Windowsでは、バックエンドはWSL2内で動作します

WindowsにNVIDIAドライバーをインストールしてWSL2から認識できるようにします。バックエンド、Python、およびモデルはディストリビューション内に配置され、`kwik setup --native`を実行することでこれらをインストールできます。ディストリビューションに割り当てるRAMを設定してください。デフォルトではWSL2はホストの約半分のメモリを使用するため、32 GBの環境では16 GBとなります。これは下限値よりも大きい設定です。`%UserProfile%\.wslconfig`に以下を追加してください：

```ini
[wsl2]
memory=24GB
swap=8GB
```

ネイティブインストールではなくDockerを使用する場合は、`nvidia-container-toolkit`をWindows上ではなく、ディストリビューション内（[01 — Install, Docker](01-install.md#docker)）にインストールしてください。

## Photoshop：推奨（必須ではありません）

パイプラインの工程において、Adobe製品は一切必要ありません。レイヤー構造を持つ `page.psd` は `kwik build` によって生成されるため、Affinity Photo、GIMP、Photopea、または Krita で問題なく開くことができます ([05 — Media specs](05-media-specs.md))。

**Adobe Photoshop (2022以降) の使用を推奨します**。これは、**Kwik Exporter** パネルが動作する唯一のアプリケーションであるためです。このパネルは UXP プラグインです。`kwik new` を実行すると、その `.ccx` ファイル（約25 MB）がプロジェクトの `UXP/` ディレクトリに配置されます。また、Photoshop `23.0.0` 以降が必要となります。デザイナーはこのパネルを使用して、ページ画像を細部まで手動で調整し、ブックへと公開します。パネルは `.psd` ファイルを解析してレイヤーや画像をエクスポートし、Solar2D の `components/` や `models/` 内の Lua をレンダリングして、`index.lua` を最新の状態に保ちます。

その違いについて、明確に説明しておく必要があります。

| who | Photoshopは必要ですか？ |
| --- | --- |
| ページを執筆し、アートをレンダリングし、ブックの構築から実行までを行う著者 | **no** |
| ブックのページ画像を調整し、手動で公開するデザイナー | **はい** — Photoshopのみで動作します。パネルには `host: PS` と定義されているため、他のアプリケーションではロードされません。 |

スキップすることも可能です。`kwik new --no-exporter` を実行すると、プロジェクトから .ccx が完全に除外されますが、それ以外の設定に変更はありません。

## ffmpeg：必要な場所にインストール

画像処理のステップでは外部ツールを呼び出しますが、リサイズ、裁ち落としのクロップ、レイヤーごとのPNG書き出し、およびレイヤー構造を保持した `page.psd` の作成はすべて Kwik 自体の機能で行われます。そのため、**ImageMagick は一切使用されません**。CLI、Exporter パネル、プロジェクトのパイプラインのいずれにおいても使用されません。`kwik icon` は `.ico` を直接書き出します。`.icns` の作成には `iconutil` が必要ですが、これは macOS に標準搭載されています（`kwik doctor` を実行すると、不足している場合に警告が表示されます）。

2つの機能が **ffmpeg** ファミリーに対応していますが、どちらもまだ完成したブックには至っていません。

| command | needs | 見つからない場合 |
| --- | --- | --- |
| `kwik record` | **ffmpeg** — シミュレーターのフレームを動画として書き出します | exit 3を実行すると、フレームは指定したディレクトリ名で保存されます。 |
| `kwik asset` (HTMLレポート) | **ffprobe** を使用して、再生時間のみを表示する | 警告が表示されますが、これはエラーではなく、期間が省略されているためです。 |
| `ogv` output | **libtheora + libvorbis を組み込んでビルドされた ffmpeg** | ステップが拒否され、`plugin.movie` がデコードできないというファイルが出力されることはありません。 |

libtheoraに関する部分は、多くの人が誤解しやすい箇所です。標準のHomebrew版`ffmpeg`には含まれなくなっていますが（`ffmpeg-full`には含まれています）、思い込みで判断する前に、まずは調査を行ってください。

```bash
ffmpeg -encoders 2>/dev/null | grep -c theora   # 0 means this ffmpeg cannot produce ogv
```

`ffprobe` は `ffmpeg` に同梱されているため、最初の2行については一度のインストールで完了します。`kwik build` にエンコーダーを自動判別させるのではなく、`kwik doctor` によって使用されるエンコーダー（D14、`media-requirements.md` RVC.3b）を報告させる必要があります。

## ツールチェーン `kwik setup` では、以下の項目について確認が行われます。

Guaardvarkおよびブックのビルドの外部に4つのツールが存在しますが、これらはどれも必須条件ではありません。ただし、特定のコマンドで必要となるため、後続のコマンドでエラーが発生するのを防ぐべく、両方のコマンドでこれらが指定されています。

| tool | ゲートとは何ですか？ | これを使用しないとどうなりますか？ |
| --- | --- | --- |
| **ffmpeg** | `kwik record`, `ogv` output | フレームを保持した状態で終了コード3が返されます。`ogv`では書き出しできません。 |
| **ffprobe** | `kwik asset` HTMLレポート内の再生時間 | レポートには警告が表示されますが、再生時間は含まれません。 |
| **python3** + `psd-tools pillow pyyaml numpy` | `kwik psd new`, `kwik icon` | どちらも pip で実行可能です。 |
| **iconutil** (macOSのみ) | `kwik icon` の `.icns` ファイル部分 | アイコンセットは保持され、`.icns` はスキップされます |

**`kwik doctor` はレポートを行い、`kwik setup` は質問を行います。** Doctor は読み取り専用で、各ツールがどのコマンドに関連しているかを表示します。Setup は不足しているツールについて質問を行い、すべての回答が終わるまで実行は行われません。

```
  ffmpeg is not installed — `kwik record` and `ogv` output need it.

  ▸ 1  install it now    brew install ffmpeg-full          (no sudo)
    2  print the command, I'll run it
    3  skip — record and ogv stay unavailable; everything else works
```

各回答の動作は、ここにある他のすべての要素と同様のルールによって制限されます。

- **権限を必要としない環境でのみインストールが提供されます** — Homebrew、`winget`、`pip --user` などが該当します。root権限が必要な環境（`apt`、`dnf`、`pacman` など）では、**セットアップ時にコマンドを表示して停止する**ため、それを実行するためのメニュー項目は作成されません。

  ```
  ffmpeg is not installed, and installing it here needs root.
  Run this, then `kwik doctor` will see it:

      sudo apt install ffmpeg
  ```

`kwik` がパスワードを要求したり、スクリプトをシェルにパイプしたり、自動でチェックを再試行したりすることはありません。問題が発生した場合は、再度 `kwik doctor` を実行してください。
- Pythonはシステムのインタープリタではなく、必ず `~/.kwik/venv` にインストールされます。そのため、インストールを承諾してもディストリビューションのPython環境を壊すことはありません。`kwik doctor` は `PATH` よりもそのvenvを優先して使用し、どちらを使用したかを表示します。
- **`--print-install` はこれらもカバーしている**ため、貼り付けるブロックはそのままテストに使用するブロックとなります。
- **非対話モード:** `--tools=install|print|skip` を指定できます（デフォルトは `ask`）。制限された環境の端末では、`KWIK_NO_DOWNLOADS=1` を設定すると `skip` として扱われます。
- **この非対称性は意図的なものです。** *model weight* が不足している場合は、要求されたツール自体が実行できないため、ロックされたセットアップは失敗します。一方で、*tool* が不足している場合は CLI で実行できる範囲が狭まるだけであり、スキップ可能です。ブックの作成、レンダリング、または実行において、これらのツールは必須ではありません。
- **ツールが存在していても、正しくない場合は「正しくない」と報告されます。** 例えば、theoraエンコーダーが含まれていない`ffmpeg`は、たとえ存在していても「ffmpeg ✓」とは表示されません。これは診断結果によるもので、セットアップでは`ffmpeg-full`が提供されます。

これらを削除する場合は、`kwik` ではなくパッケージマネージャーで行う必要があります：[01 — Install, Uninstalling](01-install.md#uninstalling)
