# 关卡设计与验证

先读一句配置。下面这一关有 16 个房间，2 只猫戴圆眼镜，其他 14 只从眼罩、双眼睁开、只睁右眼中抽取。两只眼镜猫的点击顺序不限。

```js
{ size: 4, prompt: '找齐两只眼镜猫', targets: ['glasses', 'glasses'], others: ['mask', 'awake', 'right'] }
```

- `targets` 是要放进棋盘的目标清单。同一个动作写两次，就放两只。`others` 是其余格子允许使用的动作池。
- `ordered: true` 要求按清单顺序点。提前点了后面的目标，等轮到它时仍能点。
- 动作名必须在 `POSES` 中，同时存在两套主题各三个配色。避免文字歧义。例如想找睁着眼的猫，就不要在干扰项里放睁眼的眼镜猫。
- 用 `LEVELS.length` 取得总关数。每五关为一章，章名在 `CHAPTERS`。只加一关时可以用默认的「自由挑战」。

## 20 关出题表

| 关 | 棋盘 | 招牌文字 | 目标动作 | 干扰动作 |
| ---: | :---: | --- | --- | --- |
| 1 | 3×3 | 找出唯一醒着的小猫 | awake | sleep |
| 2 | 3×3 | 谁戴着星星眼罩？ | mask | sleep、awake |
| 3 | 3×3 | 找出戴圆眼镜的小猫 | glasses | awake、left |
| 4 | 3×3 | 谁系了蝴蝶结？ | bow | sleep、mask、awake |
| 5 | 3×3 | 谁在偷偷吐舌头？ | tongue | sleep、yawn |
| 6 | 4×4 | 找出只睁左眼的小猫 | left | right、awake、sleep |
| 7 | 4×4 | 谁的额头只有一条纹？ | stripe | sleep、awake、left |
| 8 | 4×4 | 谁把两只爪都藏了？ | hidden | paw、sleep、yawn |
| 9 | 4×4 | 谁在张圆嘴打哈欠？ | yawn | tongue、left、sleep |
| 10 | 4×4 | 找出只露一只爪的猫 | paw | sleep、hidden、tongue |
| 11 | 4×4 | 找齐两只眼镜猫 | glasses + glasses | mask、awake、right |
| 12 | 4×4 | 找齐两只蝴蝶结猫 | bow + bow | sleep、mask、glasses、stripe |
| 13 | 4×4 | 找两只仅睁右眼的猫 | right + right | left、awake、sleep |
| 14 | 5×5 | 找齐三只吐舌头的猫 | tongue + tongue + tongue | yawn、sleep、bow |
| 15 | 5×5 | 找齐额头一条纹的三只猫 | stripe + stripe + stripe | left、right、sleep、awake |
| 16 | 4×4 | 眼罩 → 圆眼镜 | mask → glasses | sleep、awake、bow |
| 17 | 4×4 | 睁左眼 → 睁右眼 | left → right | sleep、awake、mask |
| 18 | 5×5 | 蝴蝶结 → 眼罩 → 一条纹 | bow → mask → stripe | sleep、glasses、left、awake |
| 19 | 5×5 | 一只爪 → 藏双爪 → 哈欠 | paw → hidden → yawn | sleep、tongue、bow、right |
| 20 | 5×5 | 左眼 → 眼镜 → 右眼 → 吐舌 | left → glasses → right → tongue | awake、sleep、mask、yawn、paw |

## 给第 21 关出题

在 `levels.js` 的 `LEVELS` 数组最后一项后加一个英文逗号，再把下面一行放到数组的结束方括号之前。先复制一份原文件，以便恢复。

```js
{ size: 5, prompt: '找齐三只眼罩猫', targets: ['mask','mask','mask'], others: ['sleep','glasses','bow'] }
```

验收时，先确认开局显示「第 1 / 21 关」。要单独试新关，让 AI 在临时副本的 `levels.js` 末尾增加 `LEVELS.splice(0, LEVELS.length - 1)`，让游戏和界面都只读最后一关。试完删除这行，完整走一次第 20 关到第 21 关的转场。

## 参考实现如何分工

| 文件 | 分工 | 修改后怎么验证 |
| --- | --- | --- |
| `levels.js` | 动作名、章名和关卡数据 | 目标数量正确，题面与图片一致 |
| `engine.js` | 排列房间、判定点击、计时与记录罚时 | 在完整源码根目录执行 `node tests/engine.cjs` |
| `index.html`、`style.css` | 底图、按钮、布局与动画 | 320 像素宽时无横向滚动，题目留在两颗星之间 |
| `app.js` | 读取图片、绘制棋盘、暂停、重玩、成绩与分享 | 换皮肤不换题，后台恢复后需要手动继续 |

引擎使用毫秒。`create(levels, seed)` 建立一局。`start(now)` 开始或继续，`pause(now)` 暂停，`tap(i, now)` 处理从 0 开始的格子编号，`hint()` 返回提示位置或 -1，`advance()` 只允许在过关后调用。`snapshot(now)` 供界面读取当前进度。总用时等于实际游玩毫秒数加上误点次数 × 2000 和提示次数 × 3000。

## 报错时怎样复现

在相同版本打开 [题号 314159](https://oakai.asia/rr-card/guide/night-cats/#314159)，第一关的醒猫在第二行第一列。题号固定布局，不保存进度。分享参考成品的挑战链接会打开绒绒卡铺的网页。自行部署时，将 `app.js` 的 `baseURL` 和 `index.html` 的网页元数据改成自己的地址。

| 操作 | 期望结果 |
| --- | --- |
| 同一步连点同一个错误房间两次，再换主题 | 只加 2 秒，红叉保留 |
| 用提示，暂停，等 10 秒再继续 | 提示仍在，只加 3 秒，暂停期间计时不动 |
| 第 11 关连点同一只眼镜猫 | 停在 1/2，点击另一只才过关 |
| 第 16 关先点眼镜，再点眼罩，最后再点眼镜 | 仅第一次误点，最终可以过关 |
| 第 20 关通关后选「再玩同一组」 | 返回第一关，位置相同，误点和提示归零 |

[回到对话课](01-ai.md) · [核对图片](02-assets.md)
