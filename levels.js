// 在此编辑关卡。每个目标占一个格子，重复出现表示需要找出多只。
// 左右均以看屏幕的人的视角为准。文件可直接在 file:// 下加载。
const POSES = {
  sleep: '熟睡', awake: '双眼睁开', left: '只睁左眼', right: '只睁右眼',
  glasses: '戴圆眼镜', mask: '戴眼罩', stripe: '额头一条纹', hidden: '藏起双爪',
  tongue: '吐舌头', bow: '戴蝴蝶结', paw: '只露一只爪', yawn: '打哈欠'
}
const CHAPTERS = ['熄灯点名', '细节巡查', '结伴寻猫', '顺序夜巡']
const LEVELS = [
  { size: 3, prompt: '找出唯一醒着的小猫', targets: ['awake'], others: ['sleep'] },
  { size: 3, prompt: '谁戴着星星眼罩？', targets: ['mask'], others: ['sleep','awake'] },
  { size: 3, prompt: '找出戴圆眼镜的小猫', targets: ['glasses'], others: ['awake','left'] },
  { size: 3, prompt: '谁系了蝴蝶结？', targets: ['bow'], others: ['sleep','mask','awake'] },
  { size: 3, prompt: '谁在偷偷吐舌头？', targets: ['tongue'], others: ['sleep','yawn'] },

  { size: 4, prompt: '找出只睁左眼的小猫', targets: ['left'], others: ['right','awake','sleep'] },
  { size: 4, prompt: '谁的额头只有一条纹？', targets: ['stripe'], others: ['sleep','awake','left'] },
  { size: 4, prompt: '谁把两只爪都藏了？', targets: ['hidden'], others: ['paw','sleep','yawn'] },
  { size: 4, prompt: '谁在张圆嘴打哈欠？', targets: ['yawn'], others: ['tongue','left','sleep'] },
  { size: 4, prompt: '找出只露一只爪的猫', targets: ['paw'], others: ['sleep','hidden','tongue'] },

  { size: 4, prompt: '找齐两只眼镜猫', targets: ['glasses','glasses'], others: ['mask','awake','right'] },
  { size: 4, prompt: '找齐两只蝴蝶结猫', targets: ['bow','bow'], others: ['sleep','mask','glasses','stripe'] },
  { size: 4, prompt: '找两只仅睁右眼的猫', targets: ['right','right'], others: ['left','awake','sleep'] },
  { size: 5, prompt: '找齐三只吐舌头的猫', targets: ['tongue','tongue','tongue'], others: ['yawn','sleep','bow'] },
  { size: 5, prompt: '找齐额头一条纹的三只猫', targets: ['stripe','stripe','stripe'], others: ['left','right','sleep','awake'] },

  { size: 4, prompt: '眼罩 → 圆眼镜', targets: ['mask','glasses'], others: ['sleep','awake','bow'], ordered: true },
  { size: 4, prompt: '睁左眼 → 睁右眼', targets: ['left','right'], others: ['sleep','awake','mask'], ordered: true },
  { size: 5, prompt: '蝴蝶结 → 眼罩 → 一条纹', targets: ['bow','mask','stripe'], others: ['sleep','glasses','left','awake'], ordered: true },
  { size: 5, prompt: '一只爪 → 藏双爪 → 哈欠', targets: ['paw','hidden','yawn'], others: ['sleep','tongue','bow','right'], ordered: true },
  { size: 5, prompt: '左眼 → 眼镜 → 右眼 → 吐舌', targets: ['left','glasses','right','tongue'], others: ['awake','sleep','mask','yawn','paw'], ordered: true }
]
if (typeof module !== 'undefined') module.exports = { POSES, CHAPTERS, LEVELS }
