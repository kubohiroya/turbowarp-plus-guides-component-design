# プラとモコの再利用のための部品づくり講座

[単元の目次](https://kubohiroya.github.io/turbowarp-plus-guides-component-design/talk-lessons/) ·
[学習パス](https://kubohiroya.github.io/turbowarp-plus-guides-component-design/learning-path.html) ·
[部品の配布・総合実習](https://kubohiroya.github.io/turbowarp-plus-guides-component-design/component-lab.html) ·
[英語版](https://kubohiroya.github.io/turbowarp-plus-guides-component-design/en/) ·
[全講座一覧](https://kubohiroya.github.io/turbowarp-plus-packages/courses.html)

部品を「使う」だけでなく、他の作品を作る人が使える部品を設計・テスト・配布する。
星集めとクイズの得点計算を共通の題材とする。機能を増やすのではなく、要求・
責務・契約・依存・正常/境界/不正入力・複数の利用側から設計を判断する。
標準Scratchのマイブロックとスプライトローカル変数だけで実習できる。
外部拡張の新規開発、Python、SQLite、実AI、GitHub認証は学習の前提ではない。

## 全15単元

| 編 | 単元 | 実習で確認するもの |
|---|---|---|
| 前編 | 01 ちょうどよいシンプルさ | 同じ要求を満たす簡単/複雑な計算、変更箇所の比較 |
| | 02 一つの部品、一つの仕事 | 計算と表示の分離、接頭語変更 |
| | 03 名前と入出力の約束 | 個数・単価・上限と結果/状態 |
| | 04 値を渡し、内部の状態を守る | 連続呼出し、ローカル出力・利用側での保存 |
| | 05 部品だけを小さく試す | 正常・ゼロ・上限、期待値故障と復元 |
| 中編 | 06 二つの用途を見て引数にする | 星/クイズで必要な可変性、固定値との対照 |
| | 07 同じ形でも違う仕事 | 独立した変更理由と誤った共通化 |
| | 08 本当に必要になってから足す | 未依頼モードが上限の契約を壊す例 |
| | 09 依存を見えるようにする | 暗黙参照と明示引数、値/メッセージ等の依存 |
| | 10 同じ約束なら交換できる | 異なる実装を未満・等値・超過・ゼロで確認 |
| 後編 | 11 エラーと境界条件を決める | 0、100、範囲外、小数とNGからの回復 |
| | 12 二つの利用側で変更を確かめる | 上限を壊す変更を複数利用側の回帰で検出 |
| | 13 使い方と制約を残す | 別の利用者が再現可能な契約と使用例 |
| | 14 部品を別の作品に渡す | sprite3の読み込み、呼出し追加、二つのSB3 |
| | 15 二つの作品で使える部品を完成させる | 自作部品・二作品・テスト・契約・他者による再現 |

各単元は問い・予想 → しくみ → 実習 → 比較と振り返りの4場面、確認問題1件、
操作・説明課題1件。会話付き作品では実習スタートの送信、実習単体SB3では
緑旗で実行。会話付き作品では上部の「変数」を押して変数一覧で値を確認し、
「会話に戻る」で続きを読む。実習単体のSB3ではステージに値が表示される。
第14〜15単元の配布物は会話付き作品とは独立した実際のSB3・sprite3。

## 既存講座との境界

既存教材の単元台本のタイトル・概要を確認した。原理の復習は必要な範囲に限り、
新講座の成果物と評価を別に設定する。既存教材の削除は行わない。

| 既存講座・関連単元 | 既存講座で学ぶこと | 新講座での適用・追加 |
|---|---|---|
| [関数](https://kubohiroya.github.io/turbowarp-plus-guides-functions/) inputs, cohesion, effects, testing | 引数と戻り値、まとまり、副作用、期待値 | 03〜05は復習を契約にまとめ、06・10・15で別作品にまたがる設計・交換・成果物を検証 |
| [変数・リストと状態の設計](https://kubohiroya.github.io/turbowarp-plus-guides-state-design/) scope, owners | 共有/ローカル、書換担当 | 04、09は部品の状態と暗黙依存の境界、同じスプライト内の連続呼出し |
| [デバッグ・テスト](https://kubohiroya.github.io/turbowarp-plus-guides-debugging/) regression, handoff | 再現、故障箇所、再発防止 | 05・11・12は部品の契約・二利用側・NG後の状態に限定 |
| [リファクタリング](https://kubohiroya.github.io/turbowarp-plus-guides-refactoring/) extract, duplicate, move | 動作を保った抽出、重複除去、移動 | 01・02・06〜10は要求から設計する。DRYの誤適用・YAGNI・交換可能性に実習を集中 |
| [リミックスと再利用](https://kubohiroya.github.io/turbowarp-plus-guides-remix/) dependencies, transfer, credit | 利用者が既存素材を調べ、移し、出典を残す | 09・13〜15は提供者の契約・依存の明示、単体sprite3の配布、複数利用例 |
| [機能拡張づくり](https://kubohiroya.github.io/turbowarp-plus-guides-extension-authoring/) contract, arguments, state | JS拡張の宣言・opcode・実装、権限と公開 | 新講座ではJSや拡張を使わず標準の部品境界を学ぶ。拡張を作る前にも受講可 |
| [メッセージと並行処理](https://kubohiroya.github.io/turbowarp-plus-guides-events/) ownership | イベント・並行処理、競合と担当 | 得点部品は逐次呼出し用。別スプライト間通信や並行安全を新講座の実装で保証しない |
| [バイブコーディング](https://kubohiroya.github.io/turbowarp-plus-guides-vibe-coding/) spec, decompose, testing, review-diff | AIに仕様を伝え、差分・テストをレビュー | ここでは先に人間が契約・可変性・テストを決める。実AIは使用しない |
| [作品の配布と発表](https://kubohiroya.github.io/turbowarp-plus-guides-distribution/) format, instructions, fresh-open | 配布形態と作品全体の初見利用 | 13〜15では部品として渡し、他作品へ組込可能な説明と試験を残す |
| [Git](https://kubohiroya.github.io/turbowarp-plus-guides-git/) | 差分、復元、版管理、共同開発 | 任意の変更記録として活用する。認証・GitHubを要求しない |

推奨履修は「変数・リストと状態の設計」「関数」「デバッグ・テスト」の必要な
単元の後。リファクタリング、リミックス、機能拡張、バイブコーディングへの
橋渡し。紙芝居制作は並行して開始可能。

## 部品の設計と配布

得点部品v1.0.0: 0〜100の整数の個数・単価・上限。数値入力に限定する。
正常なら `min(個数×単価, 上限)`、状態OK。数値範囲外または小数なら結果0・状態NG。
ネイティブ・マイブロックの戻り値レポーターではなく、同一スプライトの
ローカル変数「結果」「状態」で取得する。利用側は直後にコピーする。
文字列の厳密な型判定、複数スプライトからの直接呼出し、並行再入は保証しない。

単独sprite3には定義とローカル変数だけを含め、両作品の部品定義は同一。
星集めはSpaceキー、クイズはA/Bキーで動作する小さな二用途。別作品への取込後は
同じスプライト内へ呼出しを追加する。総合実習で部品、独立した二つの
利用作品、契約メモ、テスト、他者による利用と改善記録を作成する。

## 編集・検証・公開

Node 24、Python 3.12。guides-template（版は package.json を参照） と kamishibai-app 4.0.136、
ベース作品のハッシュを固定。公開時に生成するのでランタイムやSB3をGitに重複保存しない。

```sh
npm ci --ignore-scripts
npm run build
npm run check:locales
npm test
```

`npm test` は共通の `npm run check:variable-panel` を実行します。実習単体と会話付き作品を照合し、変数・リストの表示対象がある15単元に「変数」ボタンの案内があることも確認します。

- `story/course.json`、`story/lessons/`：順序・台本・単元の正本
- `story/activities.json`：確認問題15、実習/説明課題15
- `story/glossary.json`：統合用語索引と直接リンク
- `scripts/practice.py`：SB3と配布用sprite3を生成する開発用コード（学習者にPythonを要求しない）
- `story/component-lab.html`：配布仕様・使用例
- `story/english.html`：以前の英語実習案内のURL。英語版へ移動する
- `story/locales/en/`：英語版の訳（下記）
- `scripts/test.py`：ブロック接続、限定オペコードの解釈、変更例、契約、定義の同一性、
  キーイベントの結果、生成物と用語アンカーを検査。実Editor実機確認とは区別する。

関連: [packages #364](https://github.com/kubohiroya/turbowarp-plus-packages/issues/364)

## 英語版

[英語版を開く](https://kubohiroya.github.io/turbowarp-plus-guides-component-design/en/)

英語版は、日本語の正本に `story/locales/en/` の訳を当てて作ります。`docs/en/` を直接編集しません。

- `<単元ID>.yml`: 会話、実習の作品、目標、課題、図解の中の文の訳。`common.yml` は全単元で共通の訳、`course.yml` は講座名と追加ページの名前。
- `practice/glossary.yml`: 用語索引。`practice/clients.yml`: 配布する部品と作品（`docs/en/clients/`）の名前と背景の文。`practice/figures.yml`: 操作結果の図の見出し。
- `pages/component-lab.html`: 手書きの配布ページ。
- `figures/guide/`: 英語の操作結果の図。`npm run figures:guide -- 単元ID --locale=en` が英語のエディターから作ります。コミットします。図解 `story/lessons/figures/<単元ID>.svg` の英語版は、ビルドが日本語の図の文を置き換えて作るので、置きません。

どの訳にも原文 `ja` と訳文 `en` を書きます。日本語の原文を変えたのに訳を直していないと、ビルドが止まります。`npm run check:locales` は、日本語版とのブロック構造の一致、残った日本語、リンクを検査します。用語索引と配布作品は `scripts/locales.mjs` が仕上げ、`scripts/test-locales.mjs` が検査します。

## 操作の案内と結果の図

操作や編集を頼むときは、台詞だけで終わらせません。「使い方」の場面で、次の二つを1組にします。

1. **プラが頼む**: `ask` の台詞と同時に、とびだすガイドが `point` の場所を指します。
2. **モコが結果を見せる**: `see` の台詞に、変更後のブロックと実行後のステージの図を添えます。

定義は `story/guide.json` です。各単元で、いちばん大事な操作と、間違えやすい操作（更新の忘れ、片方だけの修正など）を選びます。

- ブロックは `{"block": 命令, "field": 変数やリストの名前, "name": 自作ブロックの名前, "has": 書かれた値, "nth": 何番目（0から）, "input": 入力欄}` で選びます。
- `edit` は変更です。`set` と `to` で値を変え、`remove` で外し、`add` と `item` ですぐ下にリストへの追加を足します。
- `npm run figures:guide -- 単元ID` が、実際の Plus Editor で変更後の作品を動かし、その結果から図を作ります。結果を手で書かず、出力された値と `see` を照らし合わせます。先に `npm i --no-save playwright` が要ります。図はコミットします。
- ビルドでは `scripts/guide.mjs` が台本に台詞を入れ直します。台本の `-guide-` の付いた台詞は直接直さず、`story/guide.json` を直します。
- 会話中は旗が話の進行に使われるので、作品は「実習スタートを送る」のクリックで動かしてもらいます。
