// 背景の絵を hooks/art.ts に書き出す。絵を変えるときはここを直して `node draw.mjs` を実行する。
// 杖は立体の面を組み立てて光を当て、その明暗を彫り線の太さに置き換えて版画にする。
import { writeFileSync } from 'node:fs'
import assert from 'node:assert'

const GROUND = '#0d0d24', BLUE = '#0000f2', GLOW = '#8585f9', INK = '#e6e6ef'
const CX = 860, CY = 490 // 1000x1000 の絵の中での光背の中心。右端に寄せて、本文の列を避ける
const ORB = 222 // 杖の先の玉の高さ。立体の座標はこの玉の中心が原点(x 右、y 下、z 手前)

let seed = 7
const rnd = (a, b) => { seed = (seed * 1103515245 + 12345) % 2147483648; return a + (b - a) * seed / 2147483648 }
const { PI, sin, cos, sqrt, abs, max, min, hypot, floor, round } = Math
const clamp = (v, a = 0, b = 1) => min(b, max(a, v))
const mix = (a, b, t) => a + (b - a) * t
const smooth = (a, b, v) => { const t = clamp((v - a) / (b - a)); return t * t * (3 - 2 * t) }
// [[位置, 値], ...] をなめらかにつなぐ
const curve = (keys, v) => {
  const i = keys.findIndex(k => k[0] >= v)
  if (i <= 0) return i ? keys.at(-1)[1] : keys[0][1]
  return mix(keys[i - 1][1], keys[i][1], smooth(keys[i - 1][0], keys[i][0], v))
}

// ---- 面を z バッファに描く
const S = 3, X0 = -262, Y0 = -200, W = 524 * S, H = 830 * S
const Z = new Float32Array(W * H).fill(-1e9), N = new Float32Array(W * H * 3)
const U = new Float32Array(W * H), V = new Float32Array(W * H), ID = new Uint8Array(W * H), K = new Float32Array(W * H)
const TILT = .2 // 少し上から見る

/** point(i, j) は [x, y, z, u, v] を返す。id は彫り方、k は彫り方に渡す値 */
function sheet(ni, nj, id, k, point) {
  const g = []
  for (let i = 0; i <= ni; i++) for (let j = 0; j <= nj; j++) g.push(point(i / ni, j / nj))
  const at = (i, j) => g[clamp(i, 0, ni) * (nj + 1) + clamp(j, 0, nj)]
  const normal = g.map((_, q) => {
    const i = floor(q / (nj + 1)), j = q % (nj + 1), a = at(i - 1, j), b = at(i + 1, j), c = at(i, j - 1), d = at(i, j + 1)
    const e = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], f = [d[0] - c[0], d[1] - c[1], d[2] - c[2]]
    const n = [e[1] * f[2] - e[2] * f[1], e[2] * f[0] - e[0] * f[2], e[0] * f[1] - e[1] * f[0]]
    const l = hypot(...n) || 1, s = n[2] < 0 ? -1 / l : 1 / l
    return n.map(v => v * s)
  })
  const sx = p => (p[0] - X0) * S, sy = p => (p[1] + p[2] * TILT - Y0) * S
  const tri = (a, b, c) => {
    const A = g[a], B = g[b], C = g[c], ax = sx(A), ay = sy(A), bx = sx(B), by = sy(B), cx = sx(C), cy = sy(C)
    const area = (bx - ax) * (cy - ay) - (by - ay) * (cx - ax)
    if (abs(area) < 1e-6) return
    for (let y = max(0, Math.ceil(min(ay, by, cy))); y <= min(H - 1, max(ay, by, cy)); y++)
      for (let x = max(0, Math.ceil(min(ax, bx, cx))); x <= min(W - 1, max(ax, bx, cx)); x++) {
        const wb = ((x - ax) * (cy - ay) - (y - ay) * (cx - ax)) / area, wc = ((bx - ax) * (y - ay) - (by - ay) * (x - ax)) / area, wa = 1 - wb - wc
        if (wa < -1e-4 || wb < -1e-4 || wc < -1e-4) continue
        const z = wa * A[2] + wb * B[2] + wc * C[2], q = y * W + x
        if (z <= Z[q]) continue
        Z[q] = z; ID[q] = id; K[q] = k
        U[q] = wa * A[3] + wb * B[3] + wc * C[3]; V[q] = wa * A[4] + wb * B[4] + wc * C[4]
        for (let m = 0; m < 3; m++) N[q * 3 + m] = wa * normal[a][m] + wb * normal[b][m] + wc * normal[c][m]
      }
  }
  for (let i = 0; i < ni; i++) for (let j = 0; j < nj; j++) {
    const a = i * (nj + 1) + j, b = a + nj + 1
    tri(a, b, a + 1); tri(b, b + 1, a + 1)
  }
}
const ROD = 1, SNAKE = 2, FEATHER = 3, ARM = 4

// ---- 杖。ろくろで挽いた形
const FOOT = 592
function rod() {
  const base = y => y < 14 || y > FOOT ? 0 : mix(8, 5.2, y / FOOT)
  const bumps = [[0, 20], [25, 11.5, 3.4], [35, 14.5, 8], [46, 11, 3], [522, 9.5, 3], [531, 11.5, 6], [540, 8.5, 2.6]] // [中心, 半径, 高さの半分]
  const r = y => max(base(y) * (y > 545 ? sqrt(clamp((FOOT - y) / 47)) : 1), ...bumps.map(([c, R, h = R]) => R * sqrt(max(0, 1 - ((y - c) / h) ** 2))))
  sheet(1500, 60, ROD, 0, (i, j) => {
    const y = mix(-20, FOOT, i), a = j * 2 * PI, q = r(y)
    return [q * sin(a), y, q * cos(a), y, a]
  })
}

// ---- 蛇。二重らせん。首は交点から外へ反り、頭は向かい合う
const HEAD = 42
function snake(side) {
  const y = t => 172 + 350 * (t * 1.28 - t * t * .28), swing = t => t < 0 ? mix(74, 46, clamp(-t / .18)) : mix(74, 15, t ** .85)
  const path = []
  for (let t = 1.07; t >= -.165; t -= .0012) {
    const a = 4 * PI * t, d = swing(t)
    const z = t < 0 ? mix(side * d * .55, 24, smooth(0, .15, -t)) : side * cos(a) * d * .55
    path.push([side * d * sin(a), y(t), z])
  }
  // 頭は首の向きから水平へ寝かせながら伸ばす
  let [x, yy, z] = path.at(-1), before = path.at(-6), dir = Math.atan2(yy - before[1], x - before[0])
  const level = x > 0 ? -PI + .12 : -.12
  for (let s = 0; s < HEAD; s += .6) {
    dir += (level - dir) * .035
    x += .6 * cos(dir); yy += .6 * sin(dir); z += .08
    path.push([x, yy, z])
  }
  const len = [0]
  for (let i = 1; i < path.length; i++) len.push(len[i - 1] + hypot(...path[i].map((v, m) => v - path[i - 1][m])))
  const total = len.at(-1)
  const at = s => { let a = 0, b = len.length - 1; while (b - a > 1) { const m = (a + b) >> 1; len[m] <= s ? a = m : b = m } const t = (s - len[a]) / (len[b] - len[a]); return path[a].map((v, m) => mix(v, path[b][m], t)) }
  const body = [[0, .7], [70, 4], [240, 9], [520, 13.4], [total - 190, 13], [total - 80, 9.6], [total - HEAD, 8.6], [total - HEAD + 13, 13.4], [total - 21, 11.6], [total - 10, 7.8], [total - 3, 5.6]]
  sheet(1400, 56, SNAKE, total, (i, j) => {
    const s = i * total, c = at(s), a = at(max(0, s - 1.5)), b = at(min(total, s + 1.5)), v = j * 2 * PI
    const T = b.map((q, m) => q - a[m]), l = hypot(...T); T.forEach((_, m) => T[m] /= l)
    // n は背の側(頭で上になる側)、b は手前
    const f = hypot(T[0], T[1]) || 1, n = [side0(path) * T[1] / f, -side0(path) * T[0] / f, 0]
    const o = [T[1] * n[2] - T[2] * n[1], T[2] * n[0] - T[0] * n[2], T[0] * n[1] - T[1] * n[0]], flip = o[2] < 0 ? -1 : 1
    const r = curve(body, s) * sqrt(clamp((total - s) / 3)), rn = cos(v) > 0 && s > total - HEAD ? r * .86 : r
    return [0, 1, 2].map(m => c[m] + rn * cos(v) * n[m] + r * .92 * sin(v) * o[m] * flip).concat(s, v)
  })
}
const side0 = path => path.at(-1)[0] > 0 ? -1 : 1

// ---- 翼。風切羽の上に雨覆を四段重ね、前縁の骨を覆う
function wing(side) {
  const arm = t => [side * (9 + 112 * t), 33 - 92 * sin(t * 1.45) ** 1.15 + 10 * t * t]
  const rows = [ // [枚数, 根元の長さ, 先の長さ, 幅, 根元の向き, 先の向き, 奥行き]
    [15, 58, 128, 10.5, 1.32, -.62, -8], [14, 38, 74, 9, 1.2, -.6, 0], [13, 24, 44, 7.6, 1.05, -.62, 6], [13, 14, 25, 6, .85, -.65, 10], [17, 9, 15, 4.6, .6, -.7, 14],
  ]
  for (const [count, near, far, wide, a0, a1, depth] of rows) for (let i = 0; i < count; i++) {
    const t = i / (count - 1), [x, y] = arm(t), long = mix(near, far, smooth(0, 1, t) * .5 + t * .5) * rnd(.95, 1.04)
    const a = mix(a0, a1, t ** .92) + rnd(-.03, .03), bend = mix(.35, -.32, t) // 根元は外へ、先は上へ反る
    const split = [rnd(.45, .6), rnd(.7, .85)]
    const line = [[0, 0]]
    for (let s = 1; s <= 60; s++) { const d = a + bend * (s / 60 - .3); line.push([line[s - 1][0] + cos(d) * long / 60, line[s - 1][1] + sin(d) * long / 60]) }
    sheet(60, 14, FEATHER, long + (split[0] > .52 ? .25 : .75), (p, q) => {
      const s = p * 60, w = q * 2 - 1, k = min(59, floor(s)), c = [0, 1].map(m => mix(line[k][m], line[k + 1][m], s - k)), d = a + bend * (p - .3)
      const half = wide * (w < 0 ? .8 : 1) * mix(.55, 1, smooth(0, .35, p)) * sqrt(clamp((1 - p) / .16)) ** .9
      return [x + side * (c[0] - sin(d) * w * half), y + c[1] + cos(d) * w * half, depth + t * 5 - i * .02 + 3.6 * (1 - w * w) - w * 2.2 + 5 * sin(p * PI) - p * 3, p * long, w * half]
    })
  }
  sheet(160, 30, ARM, 0, (i, j) => {
    const [x, y] = arm(i * 1.02 - .02), v = j * 2 * PI, r = mix(8.5, 4.5, i) * sqrt(clamp((1 - i) / .05))
    return [x + side * r * .5 * cos(v), y + r * cos(v), 9 + r * sin(v), i * 150, v]
  })
}

rod(); snake(1); snake(-1); wing(1); wing(-1)

// ---- 明暗。光は左上の手前から
const unit = v => { const l = hypot(...v); return v.map(q => q / l) }
const L = unit([-.5, -.62, .62]), HALF = unit([L[0], L[1], L[2] + 1])
const BACK = unit([.75, .45, .35]) // 影の側の弱い照り返し
const frac = v => v - floor(v), saw = v => abs(2 * frac(v) - 1)
const F = new Float32Array(W * H).fill(-1)
for (let y = 1; y < H - 1; y++) for (let x = 1; x < W - 1; x++) {
  const q = y * W + x, id = ID[q]
  if (!id) continue
  const z = Z[q], n = [N[q * 3], N[q * 3 + 1], N[q * 3 + 2]], l = hypot(...n) || 1
  const dot = v => (n[0] * v[0] + n[1] * v[1] + n[2] * v[2]) / l
  // 落ち影と、くぼみの暗さ
  let shade = 0, pit = 0
  for (let t = 1.5; t < 34; t += 1.5) {
    const px = round(x + L[0] * t * S), py = round(y + (L[1] + L[2] * TILT) * t * S)
    if (px < 0 || py < 0 || px >= W || py >= H) break
    const over = Z[py * W + px] - (z + L[2] * t)
    if (over > .6 && over < 40) { shade = max(shade, 1 - t / 40); break }
  }
  if (id === FEATHER) shade *= .5
  for (let a = 0; a < 8; a++) for (const r of [3, 7]) {
    const p = clamp(round(y + sin(a * PI / 4) * r * S), 0, H - 1) * W + clamp(round(x + cos(a * PI / 4) * r * S), 0, W - 1)
    pit += clamp((Z[p] - z - 1) / r / 1.6)
  }
  const lit = max(0, dot(L)), bounce = max(0, dot(BACK))
  const gloss = { [ROD]: [26, .8], [SNAKE]: [20, .42], [FEATHER]: [8, .16], [ARM]: [10, .25] }[id]
  let tone = .12 + .6 * lit ** 1.2 * (1 - .8 * shade) + gloss[1] * max(0, dot(HALF)) ** gloss[0] * (1 - shade) + .4 * bounce ** 1.4 * (1 - shade * .5)
  tone *= 1 - .6 * clamp(pit / 8)
  const u = U[q], v = V[q]
  let cut
  if (id === ROD) {
    cut = saw(u / (u < 20 ? 2 : 2.3))
    if (u < 20) tone = max(tone, .7 * smooth(.55, .8, dot(BACK))) // 玉の下側の映り込み
  }
  else if (id === ARM) cut = saw(u / 2.4 + v)
  else if (id === FEATHER) {
    const long = floor(K[q]), side = v < 0 ? -1 : 1
    cut = saw((u - abs(v) * 1.1) / 2.5)
    tone = tone * mix(.7, 1.2, u / long) + .07
    if (abs(v) < .75) { tone = 1.1; cut = 0 } // 羽軸
    else if (v > 0 && v < 1.7) tone *= .2
    // 羽枝の割れ目
    const gap = frac(K[q]) * .6 + (side < 0 ? .12 : .3)
    if (abs((u - abs(v) * 1.1) / long - gap) < .011 && abs(v) > 2.6) tone = 0
  } else {
    const h = u - (K[q] - HEAD), back = cos(v)
    if (h > 4) { // 頭。細かい鱗、目、口
      cut = saw(v / PI * 8.5 + h * .02)
      tone = tone * 1.1 + .05
      const face = sin(v), ey = back - .42, ex = (h - 24) / 11
      const eye = hypot(ex * 1.15, ey)
      if (face > 0 && eye < .27) { cut = .5; tone = eye > .19 ? 1 : hypot(ex + .06, ey - .07) < .07 ? 1 : 0 }
      else if (face > 0 && eye < .42) tone *= ey > 0 ? 1.5 : .3 // 目の上の張り出し
      else if (face > 0 && hypot((h - 37) / 11, back - .3) < .1) tone = 0 // 鼻の穴
      const mouth = -.26 - .2 * sin(clamp((h - 12) / 30) * PI)
      if (face > 0 && h > 13 && abs(back - mouth) < .085) tone = 0
    } else if (back < -.5) cut = saw(u / 4.6) // 腹板
    else { // 菱形の鱗
      const a = u / 6.2, b = v / PI * 8
      cut = max(saw((a + b) / 2), saw((a - b) / 2)) ** 1.5
      tone *= mix(1, .8, saw(u / 46) > .62 && back > .1 ? 1 : 0)
    }
  }
  tone = smooth(.02, .95, tone) * 1.06
  if (id !== FEATHER && n[2] / l < (id === SNAKE ? .36 : .28)) { tone = 1; cut = .3 } // 丸いものの縁の輪郭線
  // 手前の形のまわりに暗い縁を残し、重なりを切り分ける
  let near = 0
  for (const [dx, dy] of [[2, 0], [-2, 0], [0, 2], [0, -2]]) near = max(near, Z[clamp(y + dy, 0, H - 1) * W + clamp(x + dx, 0, W - 1)] - z)
  F[q] = near > 1.6 ? -.4 : tone - cut * .97
}

// ---- 白い部分の輪郭を拾い、短い相対座標のパスにする
const GRID = 4 // 1 単位を 4 目盛りの整数にして、文字数を減らす
function trace(F) {
  const next = new Map(), pos = new Map()
  const hx = (x, y) => { const k = (y * W + x) * 2, a = F[y * W + x], b = F[y * W + x + 1]; pos.set(k, [x + a / (a - b), y]); return k }
  const vy = (x, y) => { const k = (y * W + x) * 2 + 1, a = F[y * W + x], b = F[(y + 1) * W + x]; pos.set(k, [x, y + a / (a - b)]); return k }
  for (let y = 0; y < H - 1; y++) for (let x = 0; x < W - 1; x++) {
    const q = y * W + x, c = (F[q] > 0 ? 1 : 0) | (F[q + 1] > 0 ? 2 : 0) | (F[q + W + 1] > 0 ? 4 : 0) | (F[q + W] > 0 ? 8 : 0)
    if (!c || c === 15) continue
    const T = () => hx(x, y), B = () => hx(x, y + 1), Le = () => vy(x, y), R = () => vy(x + 1, y), go = (a, b) => next.set(a(), b())
    // 白を右に見て進む
    ;({ 1: () => go(T, Le), 2: () => go(R, T), 3: () => go(R, Le), 4: () => go(B, R), 5: () => { go(T, Le); go(B, R) }, 6: () => go(B, T), 7: () => go(B, Le),
      8: () => go(Le, B), 9: () => go(T, B), 10: () => { go(R, T); go(Le, B) }, 11: () => go(R, B), 12: () => go(Le, R), 13: () => go(T, R), 14: () => go(Le, T) })[c]()
  }
  const loops = []
  while (next.size) {
    const loop = []
    for (let k = next.keys().next().value; next.has(k);) { loop.push(pos.get(k)); const n = next.get(k); next.delete(k); k = n }
    loops.push(loop.map(([x, y]) => [x / S + X0, y / S + Y0]))
  }
  return loops
}
/** 折れ線の間引き(Douglas-Peucker) */
function thin(ps, eps) {
  const keep = new Set([0, ps.length - 1]), todo = [[0, ps.length - 1]]
  while (todo.length) {
    const [a, b] = todo.pop(), [ax, ay] = ps[a], dx = ps[b][0] - ax, dy = ps[b][1] - ay, l = hypot(dx, dy)
    let far = eps, k = 0
    for (let i = a + 1; i < b; i++) { const x = ps[i][0] - ax, y = ps[i][1] - ay, d = l > 1e-9 ? abs(x * dy - y * dx) / l : hypot(x, y); if (d > far) far = d, k = i }
    if (k) keep.add(k), todo.push([a, k], [k, b])
  }
  return ps.filter((_, i) => keep.has(i))
}
const area = ps => abs(ps.reduce((s, p, i) => { const q = ps[(i + 1) % ps.length]; return s + p[0] * q[1] - q[0] * p[1] }, 0)) / 2
const pair = (x, y) => `${x}${y < 0 ? '' : ' '}${y}`
function engrave(F, eps, least) {
  let d = '', ox = 0, oy = 0, count = 0
  for (const loop of trace(F).filter(p => area(p) > least)) {
    const far = loop.reduce((b, p, i) => hypot(p[0] - loop[0][0], p[1] - loop[0][1]) > hypot(loop[b][0] - loop[0][0], loop[b][1] - loop[0][1]) ? i : b, 0)
    const ps = [...thin(loop.slice(0, far + 1), eps), ...thin([...loop.slice(far), loop[0]], eps).slice(1, -1)]
      .map(([x, y]) => [round(x * GRID), round(y * GRID)]).filter((p, i, a) => { const b = a[(i || a.length) - 1]; return p[0] !== b[0] || p[1] !== b[1] })
    if (ps.length < 3) continue
    let [x, y] = ps[0]
    let part = 'm' + pair(x - ox, y - oy) // 先頭も小文字にする。M だと続く点まで絶対座標になる
    ;[ox, oy] = [x, y]
    for (const [px, py] of ps.slice(1)) { const s = pair(px - x, py - y); part += (s[0] === '-' ? '' : ' ') + s; [x, y] = [px, py] }
    d += part + 'z'; count++
  }
  return [d, count]
}
const [staff, cuts] = engrave(F, Number(process.env.EPS ?? .2), Number(process.env.LEAST ?? .6))
// 形の下に地の色を敷き、後ろの放射線が透けないようにする
const [under] = engrave(Float32Array.from(ID, id => id ? 1 : -1), .6, 4)

// ---- 光背と糸
const n1 = v => String(round(v * 10) / 10)
const wedge = (x0, y0, x1, y1, w) => { // 太さ w から先へ細る線
  const l = hypot(x1 - x0, y1 - y0), px = -(y1 - y0) / l * w, py = (x1 - x0) / l * w
  return `M${n1(x0 + px / 2)} ${n1(y0 + py / 2)}l${n1(x1 - x0 - px / 2)} ${n1(y1 - y0 - py / 2)} ${n1(x0 - x1 - px / 2)} ${n1(y0 - y1 - py / 2)}z`
}
let rays = '', threads = ''
for (let i = 0; i < 180; i++) {
  const a = i * PI / 90, r0 = 196 + (i % 2 ? 0 : 16) + rnd(-3, 3), r1 = 330 - (i % 2 ? 0 : 22) + rnd(-4, 4)
  rays += wedge(CX + r0 * cos(a), CY + r0 * sin(a), CX + r1 * cos(a), CY + r1 * sin(a), 2.6)
}
for (const [deg, spread, count] of [[-128, 34, 20], [-52, 40, 20], [158, 30, 18], [118, 38, 22], [62, 36, 20]]) {
  const a = deg * PI / 180, x = CX + 338 * cos(a), y = CY + 338 * sin(a)
  for (let i = 0; i < count; i++) { const b = a + (spread * (i / (count - 1) - .5) + rnd(-.5, .5)) * PI / 180; threads += wedge(x + 1600 * cos(b), y + 1600 * sin(b), x, y, 2) }
}

// ---- 額縁。根元の svg に viewBox を置かず百分率で描くので、窓の形が変わっても縁に沿う
const streaks = [['t', 'x="0" y="0" width="45%" height="5"', 'h'], ['r', 'x="100%" y="0" width="5" height="45%"', 'v'],
  ['b', 'x="55%" y="100%" width="45%" height="5"', 'h'], ['l', 'x="0" y="55%" width="5" height="45%"', 'v']]
  .map(([c, box, g]) => `<rect class="s ${c}" ${box} fill="url(#${g})"/>`).join('')
const stops = `<stop stop-color="${GLOW}" stop-opacity="0"/><stop offset=".5" stop-color="${GLOW}"/><stop offset="1" stop-color="${GLOW}" stop-opacity="0"/>`
const fade = [[.2, .85], [.65, .78], [.8, .68], [.855, .25], [.89, 0]].map(([o, a]) => `<stop offset="${o}" stop-color="${GROUND}" stop-opacity="${a}"/>`).join('')
const style = `.ray{transform-origin:${CX}px ${CY}px;animation:turn 900s linear infinite}@keyframes turn{to{transform:rotate(360deg)}}`
  + '.s{transform-box:fill-box}.r{transform:translateX(-5px)}.b{transform:translateY(-5px)}'
  + '.t{animation:t 28s linear infinite}.r{animation:r 28s linear infinite}.b{animation:b 28s linear infinite}.l{animation:l 28s linear infinite}'
  + '@keyframes t{0%{transform:translateX(-100%)}30%,100%{transform:translateX(230%)}}'
  + '@keyframes r{0%,25%{transform:translate(-5px,-100%)}55%,100%{transform:translate(-5px,230%)}}'
  + '@keyframes b{0%,50%{transform:translate(100%,-5px)}80%,100%{transform:translate(-230%,-5px)}}'
  + '@keyframes l{0%,70%{transform:translateY(100%)}100%{transform:translateY(-230%)}}'
  + '@media (prefers-reduced-motion:reduce){*{animation:none!important}}'
const SCENE = `<svg xmlns="http://www.w3.org/2000/svg" width="100%" height="100%"><style>${style}</style>`
  + `<defs><linearGradient id="h">${stops}</linearGradient><linearGradient id="v" x2="0" y2="1">${stops}</linearGradient><linearGradient id="fade">${fade}</linearGradient></defs>`
  + `<rect width="100%" height="100%" fill="${GROUND}"/>`
  + `<svg viewBox="0 0 1000 1000" preserveAspectRatio="xMaxYMid meet" overflow="visible">`
  + `<path fill="${INK}" opacity=".48" d="${threads}"/><path class="ray" fill="${INK}" opacity=".56" d="${rays}"/><circle cx="${CX}" cy="${CY}" r="190" fill="${GROUND}"/>`
  + `<g transform="translate(${CX} ${ORB}) scale(${1 / GRID})"><path fill="${GROUND}" stroke="${GROUND}" stroke-width="14" d="${under}"/><path fill="#d8d8e4" fill-rule="evenodd" d="${staff}"/></g></svg>`
  + `<rect width="100%" height="100%" fill="url(#fade)"/>`
  + `<rect width="100%" height="5" fill="${BLUE}"/><rect y="100%" width="100%" height="5" transform="translate(0 -5)" fill="${BLUE}"/>`
  + `<rect width="5" height="100%" fill="${BLUE}"/><rect x="100%" width="5" height="100%" transform="translate(-5 0)" fill="${BLUE}"/>${streaks}</svg>`

console.log(`背景 ${SCENE.length} 字 / 杖 ${staff.length} 字、彫り ${cuts} 本`)
if (process.env.TRY) writeFileSync(process.env.TRY, SCENE)
else {
  assert(SCENE.length < 110000, '背景が大きすぎる')
  assert(!/NaN|Infinity/.test(SCENE), '座標が壊れている')
  writeFileSync(new URL('./hooks/art.ts', import.meta.url), `// draw.mjs が書き出したもの。直接は直さない\nexport const SCENE =\n  ${JSON.stringify(SCENE)}\n`)
}
