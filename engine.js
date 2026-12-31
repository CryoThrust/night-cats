// 纯逻辑。输入时间戳由调用方提供，测试时可以精确控制时间。
const NightCats = (() => {
  const MISS_MS = 2000,
    HINT_MS = 3000
  function layout(spec, seed, index) {
    let value = (seed + index * 104729) >>> 0
    const next = (max) => {
      value = (Math.imul(value, 1664525) + 1013904223) >>> 0
      return Math.floor((value / 4294967296) * max)
    }
    const { size, targets, others } = spec
    if (
      ![3, 4, 5].includes(size) ||
      !targets.length ||
      targets.length > size * size ||
      !others.length ||
      targets.some((p) => others.includes(p))
    )
      throw Error('请检查关卡目标与干扰项')
    const cells = Array.from({ length: size * size }, (_, i) => ({
      pose: i < targets.length ? targets[i] : others[next(others.length)],
      color: next(3),
    }))
    for (let i = cells.length - 1; i > 0; i--) {
      const j = next(i + 1)
      ;[cells[i], cells[j]] = [cells[j], cells[i]]
    }
    return Object.freeze(cells.map((cell) => Object.freeze(cell)))
  }
  function create(levels, seed) {
    let index = 0,
      phase = 'loading',
      elapsed = 0,
      since = 0,
      misses = 0,
      hints = 0
    let found, cells, hinted, wrong
    function load() {
      cells = layout(levels[index], seed, index)
      found = new Set()
      wrong = new Set()
      hinted = -1
      phase = 'loading'
    }
    load()
    function clock(now) {
      return elapsed + (phase === 'playing' ? Math.max(0, now - since) : 0)
    }
    function valid(i) {
      if (!cells[i] || found.has(i)) return false
      const spec = levels[index]
      return spec.ordered ? cells[i].pose === spec.targets[found.size] : spec.targets.includes(cells[i].pose)
    }
    function start(now) {
      if (phase !== 'loading' && phase !== 'paused') return
      phase = 'playing'
      since = now
    }
    function pause(now) {
      if (phase !== 'playing') return
      elapsed = clock(now)
      phase = 'paused'
    }
    function tap(i, now) {
      if (phase !== 'playing' || !cells[i] || found.has(i) || wrong.has(i)) return 'skip'
      if (!valid(i)) {
        misses++
        wrong.add(i) // 同一个步骤，同一格误触只记一次。换目标时清空。
        return 'miss'
      }
      found.add(i)
      hinted = -1
      wrong.clear()
      if (found.size < levels[index].targets.length) return 'hit'
      elapsed = clock(now)
      phase = index === levels.length - 1 ? 'finished' : 'transition'
      return phase
    }
    function hint() {
      if (phase !== 'playing' || hinted !== -1) return -1
      hinted = cells.findIndex((_, i) => valid(i))
      if (hinted !== -1) hints++
      return hinted
    }
    function advance() {
      if (phase !== 'transition') return false
      index++
      load()
      return true
    }
    function snapshot(now) {
      const raw = clock(now)
      return {
        seed,
        index,
        phase,
        cells,
        found: [...found],
        wrong: [...wrong],
        hinted,
        misses,
        hints,
        raw,
        total: raw + misses * MISS_MS + hints * HINT_MS,
      }
    }
    return { start, pause, tap, hint, advance, snapshot }
  }
  return { create, layout, MISS_MS, HINT_MS }
})()
if (typeof module !== 'undefined') module.exports = NightCats
