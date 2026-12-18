import type { Register, ThemeColors, ThemeMessageRule, ThemeSetArgs, ThemeStyleColor } from 'claude-code'

import { makeColors } from './make-colors.js'

// 紙の色。テーマの surface-0 と、背景シーンの地の両方に使う
const PAPER = { light: '#f3efe6', dark: '#14121c' }

// カラー漫画: 昼は紙にシアンの平網、夜は藍色の夜空。人は青、Claude はマゼンタで色分けする。
const { theme, problems } = makeColors({
  label: 'Color manga',
  roles: { accent: '#1f7ae0', danger: '#e53935', success: '#2e9d4f', warning: '#e8a100', pro: '#e0207a' },
  light: {
    gray: {
      anchors: {
        'surface-0': PAPER.light,
        'surface-1': '#f9f6ef',
        'surface-2': '#ffffff',
        'text-primary': '#000000',
        'text-secondary': '#333333',
        'text-muted': '#5c5c5c',
      },
    },
  },
  dark: {
    gray: {
      anchors: {
        'surface-0': PAPER.dark,
        'surface-1': '#1b1926',
        'surface-2': '#232030',
        'surface-3': '#2b2839',
        'text-primary': '#f7f6fb',
        'text-secondary': '#d6d3e0',
        'text-muted': '#a9a5b8',
      },
    },
  },
})

// 吹き出しの地と文字はモードごとに変える(makeColors は受け取らないので後から足す)
// 地は昼は真っ白、夜は surface-1。文字は主線(黒/白)とも地とも 3:1 以上離れる灰色にする(地とは 6.69 / 5.04、主線とは 3.14 / 3.19)
const colors: ThemeColors = {
  ...theme,
  inputs: {
    ...theme.inputs,
    light: { ...theme.inputs.light, 'bg-user-message': '#ffffff', 'text-user-message': '#5c5c5c', 'bg-assistant-message': '#ffffff', 'text-assistant-message': '#5c5c5c' },
    dark: { ...theme.inputs.dark, 'bg-user-message': '#1b1926', 'text-user-message': '#8c889c', 'bg-assistant-message': '#1b1926', 'text-assistant-message': '#8c889c' },
  },
}

// カラー印刷の平網(Ben-Day): プロセスシアン 1 色の同じ大きさの点を、シアン版の網角度 15° に近い atan(2/7)≈16° の格子に並べる。
// 格子を (7,2) と (-2,7) で張ると 53 単位角ごとに繰り返す。1 枚に 53 個の点を置き、縁にかかる点は反対側にも描いて継ぎ目をなくす。
const TILE = 7 * 7 + 2 * 2
const R = 2.1 // 網の面積率およそ 26%、ピッチはおよそ 7.3pt
const SCREEN = Array.from({ length: TILE }, (_, k): [number, number] => [((7 * k) % TILE) + 0.5, ((2 * k) % TILE) + 0.5])
  .flatMap(([x, y]) => [-TILE, 0, TILE].flatMap(dx => [-TILE, 0, TILE].map((dy): [number, number] => [x + dx, y + dy])))
  .filter(([x, y]) => x > -R && x < TILE + R && y > -R && y < TILE + R)
  .map(([x, y]) => `M${x - R} ${y}a${R} ${R} 0 1 0 ${2 * R} 0a${R} ${R} 0 1 0 ${-2 * R} 0Z`)
  .join('')

// 背景シーン: ウィンドウ全体に網点を敷き、左右のパネルはその上のすりガラスになる。
// shortcut: viewBox を 14 インチの画面幅に合わせているので、それより大きい窓では網点も大きくなる。気になれば @media で倍率を変える。
const W = 1512
const H = 982
const SCENE = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${W} ${H}" preserveAspectRatio="xMidYMid slice"><style>.paper{fill:${PAPER.light}}@media (prefers-color-scheme: dark){.paper{fill:${PAPER.dark}}}</style><defs><pattern id="tone" width="${TILE}" height="${TILE}" patternUnits="userSpaceOnUse"><path d="${SCREEN}" fill="#00a0e9" fill-opacity="0.3"/></pattern></defs><rect class="paper" width="${W}" height="${H}"/><rect width="${W}" height="${H}" fill="url(#tone)"/></svg>`

const COLORS_ONLY: ThemeSetArgs = {
  colors,
  // ぼかし 0 で網点をそのまま透かし、パネル自身の色を半分かけて文字を読みやすく保つ
  backdrop: { scene: 'halftone', glass: { blur: 0, opacity: 0.5 } },
}

// 吹き出しは 64x80 の絵を 9 分割して伸ばす。本体の下端は y=50、尻尾は下の角の中に収める。
// fill の色はすべて文字と 3:1 以上ないと吹き出しごと無効になるので、主線は黒(夜は白)、人と Claude の色は fill の外の shadow でベタ影にする。
const bubble = (
  shape: string,
  slice: [number, number, number, number],
  ground: ThemeStyleColor,
  ink: ThemeStyleColor,
  shade: ThemeStyleColor,
): ThemeMessageRule => ({
  color: ink,
  backgroundColor: ground,
  fill: {
    vector: {
      viewBox: [64, 80],
      slice,
      paths: [
        { d: shape, color: ground },
        { d: shape, strokeWidth: 3.5, color: 'text-primary' },
      ],
    },
  },
  shadow: { x: 4, y: 4, color: shade }, // ぼかし 0 で、吹き出しの形どおりの右下のベタ影になる
  paddingTop: 14,
  paddingX: 22,
  paddingBottom: 42, // 尻尾のぶん下を空ける
})

// 人の吹き出し: 丸い本体、右下から外へ伸びる尻尾
const USER_SHAPE = 'M18 2H46A16 16 0 0 1 62 18V38A12 12 0 0 1 50 50L60 77L36 50H18A16 16 0 0 1 2 34V18A16 16 0 0 1 18 2Z'

// Claude の吹き出し: 角を落とした箱と、左下へ折れ曲がる稲妻の尻尾(漫画の機械音声の約束事)
const CLAUDE_SHAPE = 'M10 2H54L62 10V42L54 50H28L21 61H26L8 77L15 63H10L17 50H10L2 42V10Z'

const LOOK: ThemeSetArgs = {
  ...COLORS_ONLY,
  style: {
    Heading: { fontWeight: 'bold', letterSpacing: 1, color: 'text-pro' },
    UserMessage: bubble(USER_SHAPE, [18, 30, 46, 18], 'bg-user-message', 'text-user-message', '#1f7ae0'),
    AssistantMessage: bubble(CLAUDE_SHAPE, [18, 18, 46, 30], 'bg-assistant-message', 'text-assistant-message', '#e0207a'),
    // アメコミの黄色いナレーション枠。地が明るいので文字は両モードとも黒
    ToolUse: { color: '#000000', backgroundColor: '#ffe066', borderColor: 'text-primary', borderWidth: 2.5, radius: 0, paddingX: 10 },
  },
}

export const register: Register = on => {
  on('session.start', async ($, e, next) => {
    const unpainted = problems.find(line => line.startsWith("Desktop won't paint"))

    if (unpainted !== undefined) {
      $.ui.toast(unpainted)
    }

    try {
      // 起動直後はアプリがまだつながっておらず isDrawn が false になるが、つながれば描かれるので知らせない
      await $.theme.set(LOOK)
    } catch (error) {
      // style を受け付けないビルドでは色と網点だけにする
      $.ui.log(String(error))
      await $.theme.set(COLORS_ONLY)
    }

    return next(e)
  })

  // シーンは描く hook がないと何も出ない
  on('ui.render', { component: 'Backdrop' }, ($, e, next) => {
    if (e.surface !== 'desktop' && e.surface !== 'mobile') {
      return next(e)
    }

    const { Svg } = $.ui.resolve(e)

    return <Svg source={SCENE} alt="シアンの平網の背景" />
  })
}
