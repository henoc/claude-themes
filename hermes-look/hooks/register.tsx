import type { Register, ThemeSetArgs } from 'claude-code'

import { SCENE } from './art'
import { makeColors } from './make-colors.js'

const GROUND = '#0d0d24'
const BLUE = '#0000f2'
const GLOW = '#8585f9'

// Hermes Agent のサイトの配色。濃紺の地に電気的な青と藤色。サイトに昼の配色がないので暗色専用。
const { theme, problems } = makeColors({
  label: 'Hermes (unofficial)',
  only: 'dark',
  dark: {
    roles: {
      // 既定の塗りは水色に寄るので、サイトの青から藤色までの段を指定する
      accent: { seed: '#3333ff', fillShade: 500, stops: { 250: '#adadff', 300: '#9c9cff', 400: '#8585f9', 450: '#6b6bff', 500: '#5050ff' } },
      danger: '#ff6b7a',
      success: '#5fd68b',
      warning: '#f0b849',
      pro: '#b08cff',
    },
    gray: {
      anchors: {
        'surface-0': GROUND,
        'surface-1': '#13132a',
        'surface-2': '#19192f',
        'surface-3': '#1f1f37',
        'text-primary': '#fafaff',
        'text-secondary': '#d0d0e0',
        'text-muted': '#a3a3bd',
      },
    },
  },
})

const COLORS_ONLY: ThemeSetArgs = {
  colors: theme,
  // 会話の列とサイドバーに膜をかけない。文字の裏の線は、絵の側の fade で薄くしてある
  backdrop: { scene: 'caduceus', glass: { blur: 0, opacity: 0 } },
}

const LOOK: ThemeSetArgs = {
  ...COLORS_ONLY,
  style: {
    Heading: { color: '#fafaff', fontSize: 22, lineHeight: 30, fontWeight: 'regular', letterSpacing: -0.4 },
    // サイトの青いボタン。右上に、ページの隅と同じ白い三角
    UserMessage: {
      color: '#ffffff',
      backgroundColor: BLUE,
      fill: {
        vector: {
          viewBox: [48, 32],
          slice: [12, 12, 4, 4],
          paths: [
            { d: 'M3 0H48V29Q48 32 45 32H3Q0 32 0 29V3Q0 0 3 0Z', color: BLUE },
            { d: 'M38 0H48V10Z', color: '#ffffff' },
          ],
        },
      },
      paddingY: 10,
      paddingLeft: 14,
      paddingRight: 20,
    },
    // よくある質問の欄と同じ、藤色の点線の罫
    AssistantMessage: {
      color: '#f2f2f8',
      backgroundColor: GROUND,
      fill: {
        vector: {
          viewBox: [48, 24],
          slice: [4, 8, 4, 8],
          repeat: true,
          paths: [
            { d: 'M0 0H48V24H0Z', color: GROUND },
            { d: Array.from({ length: 16 }, (_, i) => `M${i * 3} 0h1.5v1.5h-1.5Z`).join(''), color: GLOW },
          ],
        },
      },
      paddingTop: 16,
      paddingX: 12,
      paddingBottom: 10,
    },
    ToolUse: { color: GLOW, fontFamily: ['mono'], backgroundColor: '#19192f', radius: 3, paddingX: 10, paddingY: 4 },
  },
}

export const register: Register = on => {
  on('session.start', async ($, e, next) => {
    const unpainted = problems.find(line => line.startsWith("Desktop won't paint"))

    if (unpainted !== undefined) {
      $.ui.toast(unpainted)
    }

    // 最後に設定したテーマが残るので、ほかのテーマの mod が設定し終えてから設定する
    const started = await next(e)

    try {
      await $.theme.set(LOOK)
    } catch (error) {
      // style を受け付けないビルドでは色と背景だけにする
      $.ui.log(String(error))
      await $.theme.set(COLORS_ONLY)
    }

    return started
  })

  on('ui.render', { component: 'Backdrop' }, ($, e, next) => {
    // 別のテーマの mod が設定した背景には描かない
    if (e.props.plugin !== 'hermes-look' || (e.surface !== 'desktop' && e.surface !== 'mobile')) {
      return next(e)
    }

    const { Svg } = $.ui.resolve(e)

    return <Svg isInteractive source={SCENE} alt="青い額縁の中、銅版画風に彫られた翼と二匹の蛇の杖が、放射線を背にして立つ" />
  })
}
