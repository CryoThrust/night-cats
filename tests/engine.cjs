// Run with `node tests/engine.cjs` from the project root.
const assert = require('node:assert/strict')
const fs = require('node:fs')
const { LEVELS, POSES } = require('../levels.js')
const { layout, create } = require('../engine.js')

for (const theme of ['night', 'berry']) {
  assert.ok(fs.existsSync(`assets/${theme}/scene.webp`))
  assert.ok(fs.existsSync(`art/scene/${theme}.png`))
  for (const pose of Object.keys(POSES)) {
    for (let color = 0; color < 3; color++) {
      assert.ok(fs.existsSync(`assets/${theme}/${pose}-${color}.webp`))
      assert.ok(fs.existsSync(`art/${theme}/${pose}-${color}.png`))
    }
  }
}
assert.throws(() => layout({ size: 3, targets: ['sleep'], others: ['sleep'] }, 1, 0))
assert.notDeepEqual(layout(LEVELS[0], 314159, 0), layout(LEVELS[0], 271828, 0))
for (let seed = 314159; seed < 314259; seed++) {
  const game = create(LEVELS, seed)
  let now = 1000,
    active = 0
  for (const [i, spec] of LEVELS.entries()) {
    const initial = game.snapshot(now)
    assert.equal(initial.phase, 'loading')
    assert.equal(initial.index, i)
    assert.equal(game.tap(0, now), 'skip')
    assert.equal(initial.raw, active)
    const cells = initial.cells
    assert.deepEqual(cells, layout(spec, seed, i))
    assert.equal(cells.length, spec.size ** 2)
    for (const p of [...spec.others, ...spec.targets]) assert.ok(POSES[p], `未知动作 ${p}`)
    for (const { pose, color } of cells) {
      assert.ok(spec.targets.includes(pose) || spec.others.includes(pose))
      assert.ok([0, 1, 2].includes(color))
    }
    const answers = cells.map((c) => c.pose).filter((p) => spec.targets.includes(p))
    assert.deepEqual(answers.sort(), [...spec.targets].sort())
    game.start(now)
    const order = spec.ordered ? spec.targets : [...spec.targets].reverse()
    for (const [step, pose] of order.entries()) {
      const found = game.snapshot(now).found
      const correct = cells.findIndex((c, k) => !found.includes(k) && c.pose === pose)
      assert.ok(correct >= 0)
      active += 25
      const status = game.tap(correct, (now += 25))
      const expected = i === LEVELS.length - 1 ? 'finished' : 'transition'
      assert.equal(status, step === order.length - 1 ? expected : 'hit')
      assert.equal(game.tap(correct, now), 'skip')
      assert.equal(game.snapshot(now).found.length, step + 1)
    }
    now += 500
    assert.equal(game.snapshot(now).total, active)
    assert.equal(game.advance(), i < LEVELS.length - 1)
  }
  assert.equal(game.snapshot(now).phase, 'finished')
}
// An early click on the second cat should not make it impossible to finish.
const spec = { size: 3, targets: ['mask', 'glasses'], others: ['sleep'], ordered: true }
const game = create([spec], 314159)
const find = (pose) => game.snapshot(0).cells.findIndex((c) => c.pose === pose)
game.start(0)
assert.equal(game.tap(find('glasses'), 100), 'miss')
assert.equal(game.tap(find('glasses'), 200), 'skip')
assert.equal(game.hint(), find('mask'))
assert.equal(game.hint(), -1)
game.pause(300)
assert.equal(game.tap(find('mask'), 400), 'skip')
assert.equal(game.snapshot(10000).total, 5300)
game.start(10000)
assert.equal(game.tap(find('mask'), 10100), 'hit')
assert.equal(game.hint(), find('glasses'))
assert.equal(game.tap(find('glasses'), 10200), 'finished')
assert.equal(game.snapshot(20000).total, 8500)
console.log(`通过 ${LEVELS.length} 关 × 100 个题号，素材、计时、提示、误点、顺序和去重均通过`)
