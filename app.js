'use strict'
const $ = (id) => document.getElementById(id)
const board = $('board'),
  panel = $('panel'),
  scene = $('scene')
const baseURL = 'https://oakai.asia/rr-card/guide/night-cats/'
const now = () => performance.now()
const randomSeed = () => 100000 + Math.floor(Math.random() * 900000)
const seconds = (ms) => (ms / 1000).toFixed(1)
let game,
  theme,
  nextTimer,
  toastTimer,
  serial = 0,
  dismiss,
  autoSkin = true
const state = () => game.snapshot(now())
const pics = new Map()
function path(name, skin = theme) {
  return `assets/${skin}/${name}.webp`
}
function preload(src) {
  if (!pics.has(src)) {
    const img = new Image()
    img.src = src
    pics.set(
      src,
      img.decode().catch((e) => {
        pics.delete(src)
        throw e
      }),
    )
  }
  return pics.get(src)
}
function flash(text, ms = 620) {
  clearTimeout(toastTimer)
  $('toast').textContent = text
  toastTimer = setTimeout(() => {
    $('toast').textContent = ''
  }, ms)
}
function burst(cell) {
  if (matchMedia('(prefers-reduced-motion: reduce)').matches) return
  for (let i = 0; i < 7; i++) {
    const spark = document.createElement('span'),
      angle = (2 * Math.PI * i) / 7
    spark.className = 'spark'
    spark.textContent = '✦'
    spark.setAttribute('aria-hidden', 'true')
    spark.style.left = cell.offsetLeft + cell.offsetWidth / 2 + 'px'
    spark.style.top = cell.offsetTop + cell.offsetHeight / 2 + 'px'
    spark.style.setProperty('--dx', Math.cos(angle) * cell.offsetWidth * 0.8 + 'px')
    spark.style.setProperty('--dy', Math.sin(angle) * cell.offsetHeight * 0.8 + 'px')
    board.append(spark)
    setTimeout(() => spark.remove(), 550)
  }
}
function dialog(label, title, text, buttons, escape, pose = 'sleep') {
  dismiss = escape
  $('mascot').src = path(pose + '-0')
  $('caption').textContent = label
  $('panelTitle').textContent = title
  $('info').textContent = text
  $('copybox').hidden = true
  $('learn').hidden = !['paused', 'finished'].includes(state().phase)
  $('actions').replaceChildren(
    ...buttons.map(([name, action]) => {
      const b = document.createElement('button')
      b.textContent = name
      b.onclick = action
      return b
    }),
  )
  if (!panel.open) panel.showModal()
  $('actions').firstChild.focus()
}
panel.oncancel = (e) => {
  e.preventDefault()
  dismiss?.()
}
function resume() {
  panel.close()
  if (state().phase === 'paused') game.start(now())
  else if (state().phase === 'transition') nextLevel()
}
function pause() {
  const s = state()
  if (panel.open || !['playing', 'transition'].includes(s.phase)) return
  clearTimeout(nextTimer)
  game.pause(now())
  dialog(
    `第 ${s.index + 1} 关 · 题号 ${s.seed}`,
    '已暂停',
    '根据招牌找猫，左右以屏幕为准。\n多目标关要找齐，箭头关要按顺序点。\n点错加 2 秒，提示加 3 秒。',
    [
      ['继续挑战', resume],
      ['同题从头再来', () => start(s.seed)],
      ['换一组题', () => start(randomSeed())],
    ],
    resume,
  )
}
function hud() {
  const s = state(),
    spec = LEVELS[s.index]
  const active = s.phase === 'playing'
  const count = s.found.length
  $('menu').disabled = !active
  $('theme').disabled = !active
  $('hint').disabled = !active || s.hinted >= 0
  $('hint').textContent = s.hinted >= 0 ? '已提示' : '提示 +3s'
  const clue = spec.ordered
    ? `下一只 · ${POSES[spec.targets[count]]}`
    : '找到 ' + count + ' / ' + spec.targets.length
  $('guide').textContent =
    count === spec.targets.length
      ? '找到了！'
      : spec.targets.length > 1
        ? `${clue}　·　第 ${s.index + 1} 关`
        : s.index === 5
          ? '左右均以屏幕方向为准'
          : `点错加 2 秒　·　${CHAPTERS[Math.floor(s.index / 5)] || '自由挑战'}`
  $('timer').textContent = seconds(s.total) + 's'
  $('timer').style.fontSize = s.total >= 1000000 ? '2.9cqw' : s.total >= 100000 ? '3.5cqw' : ''
}
function updateTime() {
  if (state().phase === 'playing') {
    const t = state().total
    $('timer').textContent = seconds(t) + 's'
    if (t >= 100000) $('timer').style.fontSize = t >= 1000000 ? '2.9cqw' : '3.5cqw'
  }
}
function clickRoom(i, cell) {
  const status = game.tap(i, now())
  if (status === 'skip') return
  if (status === 'miss') {
    cell.classList.add('miss')
    const spec = LEVELS[state().index]
    flash(spec.ordered && spec.targets.includes(state().cells[i].pose) ? '顺序不对 +2 秒' : '再找找 +2 秒')
  } else {
    board.querySelectorAll('.miss,.clue').forEach((b) => b.classList.remove('miss', 'clue'))
    flash('')
    cell.classList.add('found')
    cell.setAttribute('aria-pressed', 'true')
    burst(cell)
    if (status === 'transition') nextTimer = setTimeout(nextLevel, 370)
    if (status === 'finished') nextTimer = setTimeout(result, 430)
  }
  hud()
}
function rooms(s, spec) {
  board.style.setProperty('--size', spec.size)
  board.style.setProperty('--gap', spec.size === 3 ? '1.45cqw' : spec.size === 4 ? '1.15cqw' : '1cqw')
  const cells = s.cells.map(({ pose, color }, i) => {
    const b = document.createElement('button'),
      img = new Image()
    b.className = 'room'
    b.setAttribute(
      'aria-label',
      `第 ${Math.floor(i / spec.size) + 1} 行第 ${(i % spec.size) + 1} 列，${POSES[pose]}`,
    )
    b.setAttribute('aria-pressed', String(s.found.includes(i)))
    if (s.found.includes(i)) b.classList.add('found')
    if (s.wrong.includes(i)) b.classList.add('miss')
    if (s.hinted === i) b.classList.add('clue')
    img.alt = ''
    img.draggable = false
    img.src = path(`${pose}-${color}`)
    b.append(img)
    b.onclick = () => clickRoom(i, b)
    return b
  })
  board.replaceChildren(...cells)
}
async function showLevel() {
  const id = ++serial,
    s = state(),
    spec = LEVELS[s.index]
  if (autoSkin) theme = Math.floor(s.index / 5) % 2 === 0 ? 'night' : 'berry'
  hud()
  $('task').textContent = '准备房间中…'
  try {
    await Promise.all([path('scene'), ...s.cells.map((c) => path(`${c.pose}-${c.color}`))].map(preload))
  } catch {
    if (id === serial)
      dialog(
        '资源加载失败',
        '房间还没准备好',
        '请检查网络或保留完整的 assets 文件夹。',
        [
          [
            '重新加载',
            () => {
              panel.close()
              showLevel()
            },
          ],
        ],
        null,
      )
    return
  }
  if (id !== serial) return
  document.body.dataset.theme = theme
  scene.src = path('scene')
  $('theme').setAttribute('aria-label', theme === 'night' ? '切换到草莓旅馆' : '切换到星夜旅馆')
  const title = spec.prompt.replaceAll(' → ', '→')
  $('task').textContent = title
  $('task').style.fontSize = `${Math.min(4.65, 45 / title.length)}cqw`
  $('step').textContent = `第 ${s.index + 1} / ${LEVELS.length} 关`
  $('progress').replaceChildren(
    ...LEVELS.map((_, i) => {
      const dot = document.createElement('i')
      dot.className = i < s.index ? 'past' : i === s.index ? 'now' : ''
      return dot
    }),
  )
  const keyboard = board.contains(document.activeElement) && document.activeElement.matches(':focus-visible')
  rooms(s, spec)
  flash('')
  if (keyboard) board.firstChild.focus({ preventScroll: true })
  game.start(now())
  hud()
  if (document.hidden) pause()
}
function start(seed) {
  clearTimeout(nextTimer)
  panel.close()
  game = NightCats.create(LEVELS, seed)
  if (location.protocol !== 'file:') {
    try {
      history.replaceState(null, '', '#' + seed)
    } catch {}
  }
  showLevel()
}
function nextLevel() {
  if (!game.advance()) return
  const i = state().index
  if (i % 5 !== 0) return showLevel()
  const tips = [
    '',
    '注意额头、眼睛和爪子。左右按屏幕分。',
    '同一关可能藏着两三只目标猫。\n找齐才过关。',
    '按招牌上的箭头从左到右找。\n下方会显示下一只目标。',
  ]
  if (autoSkin) theme = i % 10 ? 'berry' : 'night'
  const go = () => {
    panel.close()
    showLevel()
  }
  dialog(
    `已完成 ${i} 关 · ${seconds(state().total)} 秒`,
    CHAPTERS[i / 5] || '自由挑战',
    tips[i / 5] || '继续挑战新关卡。',
    [['进入第 ' + (i + 1) + ' 关', go]],
    go,
    ['sleep', 'left', 'glasses', 'bow'][i / 5] || 'awake',
  )
}
function result() {
  const s = state(),
    score = seconds(s.total),
    key = 'night-cats.v1.best.' + LEVELS.length
  let best = ''
  try {
    const previous = Number(localStorage.getItem(key))
    const record = previous > 0 ? Math.min(previous, s.total) : s.total
    localStorage.setItem(key, String(record))
    best = `\n本机最佳 ${seconds(record)} 秒`
  } catch {}
  const again = () => start(s.seed)
  const share = async () => {
    const text = `《晚安猫旅馆》${LEVELS.length} 关我用了 ${score} 秒，点错 ${s.misses} 次，提示 ${s.hints} 次。你来试试同一组？\n${baseURL}#${s.seed}`
    try {
      await navigator.clipboard.writeText(text)
      $('actions').firstChild.textContent = '已复制同题挑战'
    } catch {
      $('copybox').value = text
      $('copybox').hidden = false
      $('copybox').focus()
      $('copybox').select()
    }
  }
  dialog(
    `全 ${LEVELS.length} 关完成 · 题号 ${s.seed}`,
    score + ' 秒',
    `找猫 ${seconds(s.raw)} 秒\n误点 ${s.misses} 次 +${s.misses * 2} 秒　提示 ${s.hints} 次 +${s.hints * 3} 秒${best}`,
    [
      ['复制同题挑战', share],
      ['再玩同一组', again],
      ['换一组题', () => start(randomSeed())],
    ],
    null,
    'bow',
  )
}
$('menu').onclick = pause
$('theme').onclick = () => {
  if (state().phase !== 'playing') return
  game.pause(now())
  autoSkin = false
  theme = theme === 'night' ? 'berry' : 'night'
  showLevel()
}
$('hint').onclick = () => {
  const i = game.hint()
  if (i < 0) return
  board.children[i].classList.add('clue')
  flash('已标出 +3 秒')
  hud()
}
document.addEventListener('visibilitychange', () => {
  if (document.hidden) pause()
})
document.addEventListener('keydown', (e) => {
  if (e.key === 'Escape' && !panel.open) {
    e.preventDefault()
    pause()
  }
})
const seed = location.hash.slice(1)
start(/^[1-9]\d{5}$/.test(seed) ? Number(seed) : randomSeed())
setInterval(updateTime, 100)
