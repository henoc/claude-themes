import type { Register, ThemeSetArgs } from 'claude-code'

import { BOARD, FRAMES, SCENE } from './art'
import { makeColors } from './make-colors.js'

const YELLOW = '#f7e08c'
const PINK = '#f8b6c4'
const BLUE = '#b5dff5'

// アメリカの学校の黒板。消し跡の残る青みの黒に、白・黄・水色・桃のチョーク。黒板は昼も暗いので暗色専用。
const { theme, problems } = makeColors({
  label: 'Chalkboard doodles',
  only: 'dark',
  dark: {
    roles: { accent: '#d8a36a', danger: '#e8867c', success: '#9cc9a0', warning: '#e3c54f', pro: '#b4a8dc' },
    gray: {
      anchors: {
        'surface-0': BOARD,
        'surface-1': '#262d33',
        'surface-2': '#2c343a',
        'surface-3': '#313940',
        'text-primary': '#eef0ee',
        'text-secondary': '#c6cdd0',
        'text-muted': '#a3adb2',
      },
    },
  },
})

const COLORS_ONLY: ThemeSetArgs = {
  colors: theme,
  // ぼかさず、サイドバーなどに落書きがうっすら透ける程度にする
  backdrop: { scene: 'doodles', glass: { blur: 0, opacity: 0.88 } },
}

// どの部品も backgroundColor を渡す。線の色が文字と近いので、ないとアプリが標準の見た目に戻す。
const SPEECH = {
  backgroundColor: BOARD,
  fontSize: 16,
  lineHeight: 25,
  paddingTop: 18,
  paddingRight: 32,
  paddingBottom: 40,
  paddingLeft: 28,
} as const
const REPLY = {
  color: '#eef0ee',
  backgroundColor: BOARD,
  fill: { vector: FRAMES.reply },
  paddingTop: 24,
  paddingRight: 28,
  paddingBottom: 26,
  paddingLeft: 28,
} as const

const LOOK: ThemeSetArgs = {
  ...COLORS_ONLY,
  style: {
    Heading: { color: YELLOW, fontWeight: 'bold' },
    UserMessage: [
      { ...SPEECH, color: YELLOW, fill: { vector: FRAMES.yellow }, rotate: -2.6 },
      { ...SPEECH, color: PINK, fill: { vector: FRAMES.pink }, rotate: 2.2 },
    ],
    AssistantMessage: [
      { ...REPLY, rotate: 0.9 },
      { ...REPLY, rotate: -0.5 },
    ],
    // 星印と、ぐにゃっとした下線
    ToolUse: {
      color: BLUE,
      fontFamily: ['mono'],
      backgroundColor: BOARD,
      fill: { vector: FRAMES.tool },
      paddingTop: 5,
      paddingRight: 18,
      paddingBottom: 13,
      paddingLeft: 30,
    },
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
    if (e.props.plugin !== 'kokuban-look' || (e.surface !== 'desktop' && e.surface !== 'mobile')) {
      return next(e)
    }

    const { Svg } = $.ui.resolve(e)

    return <Svg isInteractive source={SCENE} alt="子どもがチョークで描いた落書きが、すきまを空けて散らばる黒板" />
  })
}
