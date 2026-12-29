# Claude のテーマ集

Claude デスクトップアプリの見た目を変える mod（Claude Code のプラグイン）を集めたリポジトリです。1 フォルダが 1 テーマで、好きなものだけ入れられます。

| テーマ | 見た目 | 配色 |
|---|---|---|
| [manga-look](manga-look/README.md) | カラー漫画風。シアンの平網の背景と、人と Claude で形の違う吹き出し | ライト、ダーク |
| [hermes-look](hermes-look/README.md) | Hermes Agent のサイトに着想を得た非公式テーマ。濃紺の地に電気的な青の額縁と、銅版画風の杖 | ダークのみ |
| [kokuban-look](kokuban-look/README.md) | アメリカの学校の黒板。休み時間に描き散らかしたチョークの落書きと、手描きのふきだし | ダークのみ |

## インストール

ターミナルの Claude Code のプロンプトで（`hermes-look` の部分は入れたいテーマの名前にします）:

```
/plugin install hermes-look --marketplace henoc/claude-themes
```

シェルから:

```bash
claude plugin install hermes-look --marketplace henoc/claude-themes
```

デスクトップアプリでは `/plugin` が使えないので、プロンプト欄の横の + から Plugins を開き、Add marketplace に `henoc/claude-themes` を入れてから Add plugin で追加します。

有効にするテーマは 1 つだけにします。複数を有効にすると、最後に設定されたテーマの配色が残ります。

このリポジトリは private です。インストールできるのは GitHub でこのリポジトリを読める人だけで、その人のマシンに github.com 用の git の認証（SSH 鍵、または `gh auth login` のあとに `gh auth setup-git`）が入っている必要があります。インストール中に認証を聞かれることはありません。

## テーマを足す

1. テーマの名前のフォルダを作り、`.claude-plugin/plugin.json` と `hooks/` を置く
2. `.claude-plugin/marketplace.json` の `plugins` に 1 行足す
3. 上の表に 1 行足す
