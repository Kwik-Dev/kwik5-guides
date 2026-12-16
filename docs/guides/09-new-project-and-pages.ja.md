---
title: 新しいプロジェクト、新しいページ
description: プロジェクトの作成とページの追加を行う4つの方法（CLI、Photoshop exporter、Kwik editor、または手動での3つのファイル作成）と、それぞれの使い分けについて
order: 9
audience: author, designer, agent
updated: 2026-12-01
translation: machine
translated_model: gemma4:26b-mlx
source_hash: 936ac318b77a7275
translated_at: "2026-12-16"
---

Kwikのページは、3つのファイルとリスト内の1行で構成されています。作成方法はどれも同じですが、4つのファイルのうちどれが何を書き込むのかを理解しておくことで、ファイル間の競合を防ぐことができます。

| approach | ご利用いただけます | 書き込みます | status |
| --- | --- | --- | --- |
| **`kwik` CLI** | a terminal | プロジェクト、ブック、ページのスケルトン | **available** |
| **Kwik Exporter** (Photoshop) | 1ページにつき1つのPSD | ページの画像とLuaを、ブックのフォルダに | **available** |
| **Kwik editor** (シミュレーター) | 進行中のプロジェクト | 新しいページ、または既存のページのコピー | **available** |
| 手動で | エディター | 入力された内容 | ブロックされることはありません |

## ツールを使用する前の、ページとは何か

```text
Solar2D/App/<book>/<page>.lua                        the page's scene: which layers, in what order
Solar2D/App/<book>/components/<page>/layers/<l>.lua  one file per layer
Solar2D/App/<book>/index.lua                         the list that names the book's pages
```

`index.lua` は非常に重要な役割を担っています。ここに記載されていないページファイルは、ブックの構成要素として存在しないものとみなされます。`kwik page` とエディタのページテーブルはどちらもこのファイルを読み込み、ディスク上に存在していてもリストに記載されていないページがある場合には、警告を表示します。

## 1. kwik-CLI — Photoshopも、シミュレーターも、アカウントも不要です

```bash
kwik new my-book                     # the project: template, modules, exporter .ccx, manifest
cd my-book
kwik book new my-book p1 p2 p3       # the book and its first pages (default layer: bg)
kwik page add my-book p4             # later pages; the book is created if it is missing
kwik book                            # what exists, and whether index.lua agrees
```

`kwik new` はライセンスキーを必要とせず、テンプレートと Kwik modules 以外のネットワーク経由のインストールも行いません。Solar2D Simulator は別途ダウンロードが必要です（[01 — Install](01-install.md) を参照してください）。

`kwik book new my-book p1` を実行した際にディスク上に生成される実体は、記憶上の概念ではなく、以下の通りです。

```text
Solar2D/App/my-book/index.lua
Solar2D/App/my-book/p1.lua
Solar2D/App/my-book/components/p1/layers/bg.lua
Solar2D/App/my-book/assets/model.lua
```

Use it when the page is going to be authored in code or by an agent, or as the starting point before a PSD exists. `kwik page add --layer <file> --class <name>` is the same verb with a real layer.

## 2. Kwik Exporter — PSDがそのままページになります

プロジェクトが作成された後は、アート要素を含むすべての制作工程はPhotoshop側で行います。

1. **PSDの名前をページ名に合わせてください。** `p4.psd` は `p4` ページを公開します。つまり、ファイル名がそのままページ名となります。
2. In the panel, **Solar2D Project → select `App/<book>`** — the folder the exporter writes into.
3. **Publish** with code and images ticked. The exporter writes the page's Lua, exports the PNGs into `assets/images/<page>/`, and rewrites `index.lua` so the page is listed.

最初のクリックを行う前に、ダイアログのオプションを確認しておくことをお勧めします。「コードの公開」と「画像の公開」はそれぞれ独立したスイッチになっており、画像のみをエクスポートする「Publish」を実行した場合、前回の公開時のLuaがそのまま残ります。もしPhotoshopのPNGエクスポートに問題が発生している場合（既知のUXPバグによるもの）、コードは公開されますが画像は公開されません。20ページ分を公開する前に、まずは1ページで動作を確認してください。

この手法は、**PSDからレイヤー構造を読み取る**唯一の方法です。レイヤーの順序、名前、位置が、そのままページのレイヤーテーブルとして反映されます。

## 3. Kwikエディタ — 新規ページを作成、または既存のページをコピー

実行中のSimulator内の、エディターのページビュー（ロック / 新規ページ / ゴミ箱アイコンが表示されているページテーブル）内：

- **新しいページ** — ページテーブルの上にある new-page アイコンをクリックし、名前を入力します。ページが作成され、`index.lua` に追加されます。
- **Copy / Paste** — right-click a page → **Copy**, then right-click → **Paste**. The copy is named `<page>_copied`; rename it with the context menu's **Rename** before you use it. This is the fast path for a ten-page book where nine pages share a layout.
- **ロック** — ロックアイコンをクリックすると、そのページが固定されます。これにより、シミュレーターをリロードしても同じページに戻ることができます。これはページの設定ではなく、作業を補助するための機能です。
- **ゴミ箱** — 現在のページを削除します。

The editor writes into the same three files, so a page made here is indistinguishable from one made by the CLI — except that the editor also creates the layer folders it needs (`components/<page>/{audios,groups,timers,variables,...}`).

## 4. 手動で行う場合 — 3つのファイルとリストを使用

作業を止めるものは何もありません。Luaを生成するページ（エージェント、スクリプト、テンプレート）において、これが最短の経路です。CLIが出力する形式をコピーしてください：

`Solar2D/App/<book>/<page>.lua`

```lua
local sceneName = ...
--
local scene = require('controller.scene').new(sceneName, {
    components = {
      layers = { { bg={} } },
      audios = { }, groups = { }, timers = { }, variables = { }, page = { }
    },
    commands = { },
    onInit = function(scene) print("onInit") end
})
--
return scene
```

`Solar2D/App/<book>/components/<page>/layers/bg.lua` — one module per layer, returning `M` with `M.properties` (`name`, `x`, `y`, `width`, `height`, and the asset it draws) and the `init/create/didShow/didHide/destroy` hooks.

`Solar2D/App/<book>/index.lua` — add the page name:

```lua
local scenes = {
  "p1",
  "p2",
}
return scenes
```

注意すべき2つのポイント（どちらも測定可能です）：

- **`<page>.lua` wins.** Kwik resolves the page from `App/<book>/<page>.lua` first and only then falls back to the older `components/<page>/index.lua`. A page written in the legacy location works until the day a `<page>.lua` appears, and then the legacy file silently stops being read.
- **ハイフンを含むページ名は引用符で囲んでください。** Luaのテーブル `{ ["my-page"] = ... }` ではブラケットが必要です。ハイフンなしの `my-page` は引き算として解析されてしまうため、`require()` が失敗し、Kwikはレガシーパスへのフォールバックを行います。実際に、あるリファレンスブックが何も読み込まれなかった原因はこれでした。

## 1つのページに混ぜないでください。

| もし… | …then |
| --- | --- |
| エクスポート機能から再度ページを公開してください | its Lua **replaces** whatever you hand-edited in `<page>.lua` |
| `kwik page add` を実行して同じページを2回追加する | 2回目の呼び出しが拒否されました — ページは存在します |
| エディタを開いたまま、手動で `index.lua` を編集してください | エディタはリストをメモリ内に保持しています。ページテーブルを信頼する前に、Simulatorをリロードしてください。 |
| エディターでページを追加した後、エキスポーターから公開してください | エクスポートすると、同じ名前のファイルが書き換えられ、PSDフォルダから `index.lua` が再生成されます。 |

The rule of thumb: **the exporter owns pages that have a PSD, `kwik` owns the book and page list, and hand edits belong to pages no tool will rewrite.**

## なぜこれらが共有リポジトリで動作するのでしょうか

None of the four talks to a database, a service or a hidden store. Every one of them is a **file writer**: it creates, reads, updates or deletes files under `Solar2D/` — `App/<book>/…` for a page, `App/<book>/index.lua` for the list, `main.lua` for `env.book` / `env.page`, and any other Lua you point an editor at (`config.lua`, `Solar2D/custom/**`, a class module). A Kwik project is a git repository from the moment `kwik new` makes it — that command writes `.kwik/project.json` and the initial commit itself.

これこそが、GitHub上でブックを公開できる理由です。

- **ブック、ページ、またはすべての Solar2D Lua に対して、どのような方法でもフル・ラウンドトリップが可能です。** `kwik page add` でページを作成したり、Photoshop からパブリッシュしたり、エディタで追加して3つのファイルを直接入力したりしても、すべて*同じ*追跡対象のファイルが生成されます。`git diff` はどのツールがそれらを書き込んだかを判別できませんが、その必要もありません。
- **レビュー可能な内容を確認してください。** Luaファイルや `index.lua` の行はプルリクエストでレビュー可能ですが、PSDやPNGはバイナリファイルであるため、バイナリの差分をレビューすることはできません。公開用の出力（`components/**`、`assets/images/**`、および各ページの `.lua`）をコミットし、PSDはソースとして扱ってください。
- **`index.lua` は、あらゆる手法において書き換えが発生するファイルであるため、マージコンフリクトが非常に発生しやすい箇所です。** 例えば、2つのブランチがそれぞれ新しいページを追加しようとすると、このファイルで競合が発生します。解決策は、両方の名前をそのまま残すという単純なものですが、マージの際に誤って1行を削除してしまうと、ファイル自体はディスク上に残っているにもかかわらず、ページが「消えてしまう」という事態を招きます。
- **名前の変更と削除の挙動が、ファイルマネージャーとは異なります。** `kwik page rename` や `kwik book rename` を使用すると、その名前を参照している箇所（ブックの場合は `main.lua` 内の `index.lua` や `env.book`）も書き換えられます。Finder で名前を変更しただけでは、これらの参照が切れた状態になり、エラーではなく「ページが存在しません」という形で問題が発生します。また、`kwik page remove` / `kwik book remove` はファイルとリストのエントリの両方を削除しますが、`rm` コマンドではエントリだけが残り、同様に参照が切れた状態になってしまいます。
- **ツリー内で隠されているのは `.kwik/` ディレクトリのみです。** `.kwik/project.json` はピン（テンプレートのコミット、プラグインのタグ）を記録しており、Gitの管理対象とする必要があります。一方、`.kwik/logs/` は `kwik run` によって `.gitignore` に追加されるため、ブックを実行しても `git status` が汚れることはありません。ファイルの内容（すべてのフィールド、および v1 から v2 への移行について）は、マニュアルの [Kwik CLI → Configuration files](https://kwiksher.com/cloud-sandbox/reference/kwik_cli/configuration/) で確認できます。現在、注意しておくべき点が一つあります。プロジェクトテンプレートの `.gitignore` は `.kwik/` 全体を無視する設定になっているため、`kwik new` で作成した直後はマニフェストがコミットされません。生成されたサブディレクトリが指定されるまでは、`git add -f .kwik/project.json` を実行して追加してください。

共有のブックにおける実用的なルールは、「ツールを1つに絞る」ことではありません。それは、**「ツールを実行するたびにコミットする」**ことです。公開直後に `git status` を実行するか、`kwik page add` を行うと、変更されたファイルが正確にリストアップされます。その差分こそがレビュー対象であり、レビュアーが二度読みする必要があるのは `index.lua` だけです。
