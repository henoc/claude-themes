# hermes-look

Claude デスクトップアプリの見た目を、[Hermes Agent のサイト](https://hermesagent.com/desktop)に着想を得た配色と絵にする mod（Claude Code のプラグイン）です。

![hermes-look のイメージ。濃紺の画面を電気的な青の細い額縁が囲み、右側に銅版画風の翼と二匹の蛇の杖が放射線を背にして立つ。自分のメッセージは青い箱、Claude の返答は上に藤色の点線が入った箱](docs/preview.png)

※ ブラウザで描いたイメージです。実際のアプリの表示とは細部が違います。

- 個人が作った非公式のテーマです。Nous Research とは関係がなく、サイトのロゴ、版画、書体は使っていません。杖の絵は `draw.mjs` で描いたものです。
- 自分のメッセージは右上に白い三角の入った青い箱、Claude の返答は上に藤色の点線が入った箱になります。
- 暗い配色だけです。ライトモードの配色はありません。
- ターミナルの Claude Code ではテーマは描かれないので、見た目は変わりません。

## 絵を変える

`hooks/art.ts` は `draw.mjs` が書き出すので、直接は直しません。`draw.mjs` を直してから、このフォルダで次を実行します。

```bash
node draw.mjs
```

## インストール

```
/plugin install hermes-look --marketplace henoc/claude-themes
```

ほかの入れ方と、非公開リポジトリで必要な認証は[テーマ集の README](../README.md#インストール)にあります。
