# manga-look

Claude デスクトップアプリの見た目をカラー漫画風にする mod（Claude Code のプラグイン）です。

![manga-look のイメージ。左がライトモード、右がダークモード。網点の背景の上に、青い線の丸い吹き出し、ツール実行の四角い枠、マゼンタの線で稲妻形の尻尾がついた吹き出しが並ぶ](docs/preview.png)

※ ブラウザで描いたイメージです。実際のアプリの表示とは細部が違います。

- 吹き出しは白地に黒い主線（ダークモードでは白い主線）です。自分のメッセージは青いベタ影の丸い吹き出し、Claude の返答はマゼンタのベタ影で稲妻形の尻尾がついた吹き出しになります。
- ツールの実行は、アメコミのナレーション枠のような黄色い四角になります。
- 背景はプロセスシアン 1 色の平網（同じ大きさの点を約 16° 傾けて並べた網点）です。
- ライトモードとダークモードの両方に対応しています。
- ターミナルの Claude Code ではテーマは描かれないので、見た目は変わりません。

## インストール

ターミナルの Claude Code のプロンプトで:

```
/plugin install manga-look --marketplace henoc/manga-look
```

シェルから:

```bash
claude plugin install manga-look --marketplace henoc/manga-look
```

デスクトップアプリでは `/plugin` が使えないので、プロンプト欄の横の + から Plugins を開き、Add marketplace に `henoc/manga-look` を入れてから Add plugin で追加します。

このリポジトリは private です。インストールできるのは GitHub でこのリポジトリを読める人だけで、その人のマシンに github.com 用の git の認証（SSH 鍵、または `gh auth login` のあとに `gh auth setup-git`）が入っている必要があります。インストール中に認証を聞かれることはありません。
