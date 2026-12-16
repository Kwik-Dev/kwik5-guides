---
title: ブックの封印
description: 完成したブックに付与される検証可能なシールの仕組み — その証明内容、証明できないこと、Kwikが実際に保存しているもの（1つのハッシュ値）、そして双方の側における役割について
order: 8
audience: author, designer, agent
status: available on stage — build, verify, link, unlink, publish, withdraw, colophon, attest, anchor and the daily anchor job all run against the stage cloud
updated: 2026-11-26
translation: machine
translated_model: gemma4:26b-mlx
source_hash: 6e7011f979cd1ba6
translated_at: "2026-12-16"
---

# ブックの封印

> **Available on stage.** `kwik provenance build`, `verify`, `link`, `unlink`, `colophon`, `attest` and `anchor` all exist; two real projects are sealed (`kwik5-project-template`, `biscuit-comes-home`), and the cloud's half runs against the stage deployment with an ES256 key. The daily anchor runs too: two days are published (`2026-11-25`, `2026-11-26`), and the [club page](https://kwiksher.com/cloud-sandbox/club/) counts them from the manifests themselves. The bucket rule that keeps a published manifest past seven days is set (2026-11-26), and the nightly job writes an OpenTimestamps proof beside each manifest — it ran for the first time that night, so #17 is closed. The one dated loose end: objects written before the rule changed keep the old 7-day header until R2's migration sweep finishes (by 2026-11-27T06:21Z). The design is [`../provenance-plan.md`](../provenance-plan.md), the reasoning [`../membership-model.md`](../membership-model.md) §7.

完成したブックは、どこかでレンダリングされたページ画像、クロップ済みの画像、レイヤー構造を持つ `page.psd`、そしてアニメーションごとの `ogv` ファイルといった、ファイルの集まりに過ぎません。現状では、これらのファイルを一つに結びつける手段はなく、それらがどこから来たのかを確認する方法もありません。**ブックの封印（The book's seal）**とは、その結びつきを実現するものです。それは、ブックのバンドル内に含まれる `book.provenance.json` という一つの小さなファイルです。このファイルには署名が施されており、オフラインの状態やアカウントがない環境、あるいは `kwik` 以外のソフトウェアがインストールされていない環境であっても、検証が可能です。

## 実証されている内容

| Proves | 証明されません |
| --- | --- |
| これらのバイト列は、生成されたバイト列と完全に一致します（アーティファクトごとの `sha256`） | 人間がそのブックを執筆、または承認したことを示す |
| 各ファイルがどのパイプラインのバージョンとどのツールによって生成されたか | 著作権の帰属、独創性、または著作権の所有者について |
| クラウドレンダリングについて：そのジョブにおける、その時刻の、Kwik CloudのGPUが生成したファイル | 入力されたキャストにライセンスが付与されていること、または出演者が同意していること |
| 組み立てられたファイルは他の場所からではなく、それらのレンダリングから生成されたものです。 | その本が面白いかどうか |
| セットは、指定した日付（アンカー設定後 — 以下参照）以前に存在していました。 | 原稿、プロンプト、またはシーンのテキストに関するあらゆる事項 |

覚えておくべき一文、そして `kwik verify` が出力する一文があります。それは、**「プロベナンス（出所）は、作成者ではない」**ということです。

## 2つのイシュー発行体、そしてその重要性について

すべてのアーティファクトには、実際に作成した人物の署名が入っています。そのため、その印は「誰が何を作ったのか」という証明になります。

| File | 制作： | 署名者： |
| --- | --- | --- |
| page image (`art/<job>.png`) | クラウド上のGPU | **Kwik Cloud** — レンダリング履歴を自身で確認できます |
| アップスケール、裁ち落としクロップ、`page.psd`、`ogv`、`mp4` | `kwik` を実行しているマシン | **you** — `kwik setup` で作成され、一度もアップロードされていないデバイスキー |

あなたのマシンがそのブックを組み立てたため、あなたのコピーにはグラフのすべてが含まれています。クラウド上のコピーは、クラウドが行った処理のみを保持しているに過ぎません。どちらかがもう一方の代わりを、黙って務めることはできないのです。

That split also makes a book *partly* verifiable, honestly: if you touch up a page in Photoshop after the build, that page is reported as **`changed since it was sealed`** — `fail page/03/page.psd  changed since it was sealed` — and the seal says so instead of pretending otherwise. Re-running the build records the new bytes and **drops** the stale derivation edge, so the receipt stops claiming a source it can no longer point at. A `chain BROKEN at <file> ← <digest>` line is a different finding: that file was sealed against a source the document no longer contains, which is what a rebuild that dropped the source looks like.

## 3つのレベルがありますが、いずれもウォレットは必要ありません。

| Level | 製品内容 | ウォレットが必要ですか？ |
| --- | --- | --- |
| **シールのみ** | バイトデータそのものと、その署名者は確定していますが、日付はあくまで「主張」に過ぎません。 | no |
| **+ デイリーアンカー** | さらに「このセットは <date> またはそれ以前に存在していた」という情報が追加されます。ナイトリージョブがその日のリーフをMerkel化し、マニフェストを公開します。コストは32バイトのサブミッション（`kwik provenance anchor`）1回分です。 | **no** |
| **+ 公開メモ** | ウォレットネイティブのリーダーが最初に確認する場所に、同じ証明を配置します | **no** |

アンカーは信頼するものではなく、検証するためのものです。`--anchor` を使用すると、その日のマニフェストを取得し、マニフェスト自身のリーフリストから Merkle ルートを**再計算**した上で、初めて指定されたリーフを探索します。ブックが公開済みマニフェスト内に存在する場合は `0` を返し、その日のマニフェストがまだ存在しない場合は **`4`** を返します。タイムスタンプの検証ができなかった場合に `0` が返されることはありません。

ここでの「オンチェーン」とは、トークンではなく**タイムスタンプ**を意味します。Sealのハッシュ値のバッチは、1日1回、あらかじめ決められたスケジュールに従って弊社によって公開タイムスタンプへと記録され、その証明は誰でも取得可能なプレーンなJSONファイルとして公開されます。ユーザーが何かを保持したり、購入したり、ステーキングしたり、ガス代を支払ったりする必要はありません。設計段階でウォレットを使用しない仕組みになっているため、手順の中にウォレットの記載もありません。たとえ明日すべてのチェーンが消滅したとしても、お客様のSealは引き続き検証可能であり、署名された状態が維持されます。

## 読者が実際に目にするページ：奥付

JSONファイルは、読者が直接開くものではありません。印章が表示されるのは**colophon page**（奥付ページ）です。これはブックの最後にあるクレジットページであり、そこに印章を載せることができます。

```
        Biscuit Comes Home
        text and pictures · A. Author
        imprint · Kwik Studio, 2026

        rendered with the Kwik pipeline 0.9.3
        seal bk_9f3c… · 2026-12-01 · verify with `kwik verify`
```

単なる装飾にとどまらない、2つの特徴があります。

- **すべての言葉はあなたのものです。** タイトル、クレジット名、版元、版数 — すべてご自身で入力してください。私たちはお客様のお名前を把握していないため、記録から自動的にページを埋めることはありません。
- **このページはシールの一部です。** `page/colophon` はプロベナンスグラフ内のアーティファクトであるため、ビルド後にコーロフォンを編集すると、編集されたページ画像と同様に**「`changed since it was sealed`（シール作成後に変更されました）」**と報告されます。これには派生エッジは含まれません。ページはアーティファクトのバイトからではなく、ブックのメタデータから生成されるためです。

この機能において、**取り消しができない**唯一の工程があります。それは、ページがブックとして、ホストや読者へと配信されるプロセスです。オプトインを行うと名前が刻印されますが、これを元に戻すには再ビルドを行うしかありません。しかも、まだ配布されていないコピーに対してのみ有効です。そのため、これはリンクとは別の選択肢となっており、プロンプトにもその旨が記載されています。

日本の出版用語では、これら2つは異なる概念です。ページに表示されるマークについて、**奥付**はcolophon page（奥付のページ）を指し、**落款**は作品に押された作者の印（maker's seal）を指します。

## 実行環境

全9種類のコマンドが用意されています。`build`、`verify`、`link`、`unlink`、`colophon` はローカル環境でオフラインで動作します。一方、`attest`、`anchor`、`verify --anchor`、`publish`、`withdraw` はクラウドと通信を行いますが、送信されるのはハッシュ値、不透明なID、および公開鍵のみです。ファイルや氏名が送信されることはありません。

```bash
kwik provenance build .            # hash the tree, write book.provenance.json (your device key)
kwik provenance build . --include 'Photoshop/biscuit/**' --include 'Solar2D/**'
kwik verify book.provenance.json   # re-hash the files, check the signature
kwik verify book.provenance.json --no-files   # a reader on another machine: signature only
kwik provenance link .             # let the book count towards a membership (a public key)
kwik provenance unlink .           # remove the holder key from your document (local; re-signed)

kwik provenance attest .           # the cloud's half: render hashes only, never a file
kwik provenance anchor .           # submit the 32-byte leaf for the daily timestamp
kwik verify book.provenance.json --anchor --base-url <deployment>   # find this leaf in a published manifest
kwik provenance colophon . --name "A. Author" --imprint "Kwik Studio"   # the credits page (奥付)
kwik provenance publish .          # list this book in the club index (needs `link` first)
kwik provenance withdraw bk_…      # remove the listing; the book keeps verifying
```

検証はデフォルトでローカルかつオフラインで行われ、単一の判定ではなく分割された結果が出力されます。CLIで作成したブックのレンダー数は **0** となります。これは `build` がツリーのハッシュを作成する際、どのバイトがGPUから生成されたかを判別できず、すべてを `assembly` と宣言するためです。`render` 行は、ドキュメントを送信する側がジョブの内容を把握している場合にのみ表示されます。現在の仕様では、それはCLIではなくクラウド独自のアップロードパスとなります。

ローカルで作成した、他に何も配置されていないブック。これが実際の実行結果です：

```
 ok signature ok (kwik, device key local-c7ef2706)
    artifacts 2/2 ok
    issuers   render 0 (kwik cloud, not attested) · assembly 2 (kwik) · unscoped 0
    book id   bk_517b5ac94b709a8816713ece5ed7af39
    anchored  no — the date is claimed, not proven
    provenance is not authorship
```

クラウド上のファイルがドキュメント（`book.provenance.cloud.json`）の半分にある状態で同じコマンドを実行すると、1行追加され、`issuers` の行の「not attested」という表示が消えます。

```
    issuers   render 0 (kwik cloud) · assembly 2 (kwik) · unscoped 0
    cloud     ok · 0 render row(s) attested · 0 unverified
```

これらは「not attested」と同時に表示されることはありません。そのサフィックス（接尾辞）こそが、クラウドドキュメントが存在しないことを示す明確なシグナルです。

## 「stamp」や「receipt」ではなく、なぜ「seal」なのか

| word | なぜそうしないのでしょうか？ |
| --- | --- |
| *receipt* | 領収書は二者間の取引を証明するものです。ローカル署名には相手方が存在しません。また、「領収書」という言葉はすでに支払いの証明を意味しており、意図とは異なる方向性の言葉になってしまいます。 |
| *stamp* | 郵便料金、日付スタンプ、そして「ゴム印」（思考停止した承認）といった意味があります。また、タイムスタンプツール（`ots stamp`）が行う動作そのものでもあるため、この言葉は成果物ではなく「行為」を指しています。 |
| **seal** | トランザクションを伴わない認証であり、それは落款とまさに同じ役割を果たします |

コードを記述する際の技術的な名称は以下の通りです。ファイルは**provenance document**、各署名は**attestation**（ローカルまたはクラウド）、そしてその結果を*seal*と呼びます。

## シールは収集されますか？

**いいえ。印影のデータベースは存在しませんし、存在すべきでもありません。** ドキュメントはユーザーのブックバンドル内に保存されます。クラウド署名はユーザーの手元に戻り、ペイロードがどこかに保管されることもありません。Kwikとのやり取りの後に残るのは**32バイトのハッシュ値**のみです。なお、タイムスタンプの性質上、そのハッシュ値は日次タイムスタンプによって公開されることになります。

Kwikが保持するすべてのアイテムの完全なリストです：

| What | 導入場所 | 所要時間 | Why |
| --- | --- | --- | --- |
| **あなたの証明書** (`book.provenance.json`) | お客様のブックバンドルのみ | 永遠に、あなたのもの。 | オフラインでの認証および、継続的な動作が必須です。 |
| **クラウドの構成要素** (`book.provenance.cloud.json`) | attestコールによって返され、CLIに保存されます | 永遠に、あなたと共に | 署名は保管されるのではなく、返却されます。 |
| **アンカーされたブックごとに1つのリーフハッシュ** (32 bytes) | 本日の**公開**マニフェスト | 永続的、かつ公開状態 | それはアンカーの入力であると同時に、その証明でもあります |
| 検証したアーティファクトのハッシュ値 (`jobs.output_sha256`) | ジョブの行の横にある、当社の台帳 | 行を使用して | これは、すでに保持しているファイルを30日間記述するものであり、新たなリスクにさらされることはありません。 |
| アテステーションカウンター（`customer`, `day`, `count`） | 当社の台帳 | 90 days | レート制限。**コンテンツではなく、数値です** |
| ドキュメント内の **`holder` パブリックキー** — これは `kwik provenance link` を実行した場合のみ表示されます | サーバーではなく、**お客様のドキュメント**として保存されます | リンクを解除するまで | それはあなたのブックを数えられるものにするものであり、鍵となるものです。決してあなたの名前ではありません。 |
| **クラブインデックスへの掲載** — `kwik provenance publish` を実行した場合のみ反映されます | クラウドの1行のデータ：ホルダーキー（16文字で表示）、不透明なブックID、およびマニフェストですでに公開されているリーフ | `kwik provenance withdraw` を実行するまで | これは、誰も数値を入力することなく、クラブのページが座席数やブックをカウントする仕組みです。**名前も、メールアドレスも、書類も必要ありません**。また、ワークフローを終了しても、ブックとその領収書は検証可能な状態で残ります。 |

### Kwikでは、決して復元できないものがあります

原稿、アートワーク、プロンプト、シーンのテキスト、キャストや被写体の名前、そしてライセンスキー。これらはすべてシールには含まれていないため、私たちが保持している情報からそれらを再生成することは不可能です。リーフハッシュは「コンテンツを含まない」ドキュメントのダイジェストです。ハッシュ値を知ったとしても、そのブックの内容を知ることはできません。

### それが依然として示していること — 率直に言えば

**公開済み**のブックを所有している方は、そのハッシュ値を生成してその日のマニフェストと照合することで、その日にいくつのドキュメントがアンカーされたかを確認できます。それがタイムスタンプの役割であり、それによって誰のブックであるかが特定されることはありません。ただし、ホルダーキーをオプションで選択している場合は、ブックごとに意図的なリンクが作成されることになります。

### オプトアウトと削除

| お客様のニーズに合わせて | 翻訳対象のテキストを入力してください。 | Effect |
| --- | --- | --- |
| 痕跡は一切ありません | `attest` や `anchor` は実行しないでください。 | データはローカルのディスクにのみ存在します。サービス側にはドキュメントのコピーは保存されず、送信された32バイトのリーフのみが保持されます。 |
| メンバーシップへのリンクを解除します | `kwik provenance unlink book.yaml` | removes the holder key **from your document** and re-issues it — a local change, no server involved. A club-index listing is a separate row and survives until `kwik provenance withdraw <bk_…>` |
| クラブのインデックスを解除します | `kwik provenance withdraw <bk_…>` | リスティングの行を削除します。座席とブックは公開カウントから除外され、指紋は消滅します。ドキュメントとそのレシートは引き続き検証可能です（リーフはアンカーを解除できない仕様であり、その必要もありません）。 |
| お客様に関する情報の削除 | `kwik provenance withdraw <book>` for a listing, or ask | リスティングは1行で構成され、リクエストに応じて継続されます。公開されているリーフはそのまま残ります（アンアンカリングは不可能であり、それは私たちが一度も所有したことのないドキュメントのハッシュです）。 |

アカウントの作成は一切不要です。また、利用の際に理由を説明する必要もありません。

## ユースケース — あなたとKwikのために

### 著者、イラストレーター、スタジオの皆様へ

| Situation | このシールの機能 |
| --- | --- |
| クライアントやパブリッシャーへの納品 | プロジェクトそのものを共有することなく、受け取ったファイルがパイプラインによって生成されたものであること、およびどのバージョンのパイプラインによって生成されたものであるかを証明できます。 |
| **「このページは正しく表示されていません」** | ジョブIDによる検索ではなく、単一のファイルで管理します。シード値、ツールバージョン、アーティファクトのハッシュ値がすべて含まれているため、意図した通りの再現が可能です。 |
| デザイナーがページを微調整します | チェーンによって、どのページがパイプラインから生成され、どのページがパイプライン外で編集されたかが判別できるため、混在したブックであっても検証不能ではなく、その履歴が「正確に」記録されます。 |
| **Credits** | 奥付のページには、あなたの名前、インプリント、そして印章がブック自体に記載されます。これにより、読者がクレジットを確認できるようになります。 |
| 2年後の再来をお待ちしております | どのパイプラインのバージョン、ツールチェーン、およびシードを使用してそのブックが作成されたかを表示します。これにより、再版や新版の作成を確実な状態から開始できます。 |
| 学校、図書館、入札案件 | 調達ファイルは、ユーザーや弊社を信頼することなく、バイヤーが直接確認することができます。 |
| **ポートフォリオ / クラブへの参加資格** | ブックを公開鍵にリンクさせることで、自身の作品群を集計可能なものにし、さらに引き出し（withdraw）も可能にできます。 |

失うものはありません。デフォルトでは何も失うことはありません。公開されたブックはすでにパブリックな状態であり、そのハッシュ値を追加しても、すでにそのブックを所有している人に対して新たな情報を与えることはないからです。

### Kwikについて

| Situation | 購入できるもの |
| --- | --- |
| **Support** | お客様自身がエビデンス（証拠）を保持しているため、当方のルックアップ作業は不要になります。これにより、トリアージのコストを削減できるだけでなく、「本当に意図した通りにレンダリングされているか」という問いに対しても、双方向から検証が可能になります。 |
| **クラブの主張** | 「100席 · 340冊のブックを出荷済み · すべて検証可能」— 公開マニフェストから数え上げることができ、偽造不可能です。コストはハッシュの保存に必要な容量のみです。 |
| 監視を受けることなく、資格を得る | 「作品の公開実績」を求めるメンバーシップゲートに対し、個々のブックを保存するのではなく、その証跡（ブックのハッシュ値 + 公開URL）を渡す仕組みです (`../membership-model.md` §2b) |
| **信頼性を機能として提供** | 汎用的な画像APIでは、「私たちのパイプラインが実行した処理の結果はこちらです。ご自身でご確認ください」といった説明を安価に行うことはできません。 |
| 過剰な主張を控える規律 | 「does not prove」の表は、双方を保護するためのものです。私たちは作者であることを暗示することはありません。そのため、シールが意図しない法的約束となることはありません。 |
| 継続リスク | 私たちは子供の絵本に関する情報を一切保持していないため、万が一情報が流出したとしても、それは私たちが一度も所有したことのないドキュメントのハッシュ値に過ぎません。 |

失われるもの：誰が何を作成したかを特定することはできません。それがこの設計におけるトレードオフです。そのため、このページのすべての文章は、作成者ではなく「ドキュメント」に焦点を当てています。

## 対象外となるもの

- **著作権登録ではありません。** これは制作に関する証拠を示すものであり、所有権を証明するものではありません。
- **これはDRMやコピー防止策ではありません。** 何らかの動作を制限するものではありません。
- **お客様のブックのコピーが当社のサーバーに保存されることはありません。** 情報が流出するリスクも、データを削除する必要もありません。
- **コロフォンはピクセルではなく、コンテンツです。** `colophon` は `page/colophon.json` と `.txt` を書き込み、それらを封印します。そのテキストをページとして描画するのはブック自体の役割であり、ランタイムによって実行されます。このコマンドの動作範囲からは意図的に切り離されています。
- **ウォレット、トークン、または投資に関するものではありません。** 購入するものや、保有するものはありません。
- **必須ではありません。** シール（seal）がなくても、ブックとして成立します。ビルド、公開パス、またはシミュレーターのいずれにおいても、シールの存在に依存することはありません。
- **再ビルドでは再現できません。** シールはバイトの出所を示すものであり、2度目のビルドで全く同一のバイトが生成されることを保証するものではありません（例えば、PSDにはタイムスタンプが含まれるためです）。

## よくある質問

ドキュメントで回答するのではなく、こちらに記録しています。これらが、どの製品を採用するかを決定するためです。

1. シールの保存形式は、`book.yaml` と同じディレクトリに単独のファイルとして置くか、あるいは `book.yaml` 内のセクションとして含めるかのいずれかです（YAMLを書き換えると署名が無効になるため、単独のファイルとして保存する方法を推奨します）。
2. `kwik publish` を実行した際に、シールがホストへ自動的に転送されるかどうかを設定します。
3. 一部が手動で編集されたブックでもメンバーシップの対象となるのか、それとも完全に完全な状態のチェーンのみが対象となるのかについて。
4. このシールがツールチェーンのバージョン（psd-tools, Pillow, ffmpeg）を固定するのか、それともスクリプトのみを固定するのかについて。
5. 奥付のページをデフォルトで生成するか（印のラインは任意）、あるいはリクエストがあった場合のみ生成するかは、一度決定すると変更できない選択です。そのため、デフォルトで生成される設定にすることは適切ではありません。

## デザインの拠点

|  |  |
| --- | --- |
| デザインと段階的な計画 | [`../provenance-plan.md`](../provenance-plan.md) |
| その存在理由と、所属しているメンバーシップについて | [`../membership-model.md`](../membership-model.md) §2b, §7 |
| ペイロードが従うルール | [`../kwik-cloud-plan.md`](../kwik-cloud-plan.md) §6 (C8) |
| その料金体系とクレジットモデル | [`../decisions.md`](../decisions.md) D13 |
