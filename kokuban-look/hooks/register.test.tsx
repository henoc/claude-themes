import { expect, test } from 'claude-code/testing'

const START = { cwd: '/', surface: 'desktop', isInteractive: true } as const

test('起動すると黒板の見た目を一度で設定し、色の問題を知らせない', async ($, on) => {
  const sets: unknown[] = []
  const toasts: unknown[] = []
  let setsBeforeStart = -1
  on('session.start', (_, e) => {
    setsBeforeStart = sets.length

    return { cwd: e.cwd }
  })
  on('ui.toast', (_, e) => {
    toasts.push(e)

    return { value: undefined }
  })
  on('theme.set', (_, e) => {
    sets.push(e)

    return { value: { isDrawn: true, requestId: 'backdrop' } }
  })
  await $.session.start(START)

  expect(setsBeforeStart).toBe(0) // ほかの mod の開始処理より後に設定する
  expect(sets).toHaveLength(1)
  expect(sets[0]).toEqual(expect.objectContaining({ style: expect.any(Object) }))
  expect(toasts).toHaveLength(0)
})

test('style を拒むビルドでは色と背景だけで設定し直す', async ($, on) => {
  const kept: unknown[] = []
  on('ui.log', () => ({ value: undefined }))
  on('session.start', (_, e) => ({ cwd: e.cwd }))
  on('theme.set', (_, e) => {
    if (e.style !== undefined) {
      return { deny: 'unknown attribute style' }
    }
    kept.push(e.backdrop)

    return { value: { isDrawn: true, requestId: 'backdrop' } }
  })
  await $.session.start(START)

  expect(kept).toHaveLength(1)
})

test('背景の絵をエンジンが受け付ける', async $ => {
  const ui = await $.ui.mount({
    plugin: 'kokuban-look',
    surface: 'desktop',
    component: 'Backdrop',
    props: { scene: 'doodles', plugin: 'kokuban-look', glass: { blur: 0, opacity: 0.88 } },
  })

  // isInteractive がないと静止画になり、描く動きが出ない
  expect((await ui.find({ type: 'Svg' }))?.props.isInteractive).toBe(true)
  await ui.unmount()
})

test('ほかの mod の背景には割り込まない', async $ => {
  const ui = await $.ui.mount({
    plugin: 'kokuban-look',
    surface: 'desktop',
    component: 'Backdrop',
    props: { scene: 'koi-pond', plugin: 'theme-examples', glass: false },
  })

  expect(await ui.find({ type: 'Svg' })).toBeUndefined()
  await ui.unmount()
})
