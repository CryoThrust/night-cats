// Rebuild learn.html from the three lessons. Requires marked 17 for this step only.
const fs = require('node:fs')
const { parse } = require('marked')
const lessons = ['01-ai', '02-assets', '03-levels']
const body = lessons
  .map((name, i) => {
    let text = fs.readFileSync(`docs/${name}.md`, 'utf8')
    if (i === 0) text = text.replace(/^\[下载练习包\].*$/m, '')
    for (const slug of lessons) text = text.replaceAll(`(${slug}.md)`, `(#${slug})`)
    const html = parse(text.replace(/\((\w+\.jpg)\)/g, '(docs/$1)'))
      .replace(/<table>/g, '<div class="scroll"><table>')
      .replace(/<\/table>/g, '</table></div>')
      .replace(
        /<pre><code class="language-text">([\s\S]*?)<\/code><\/pre>/g,
        '<section class="prompt"><pre><code>$1</code></pre><button type="button">复制这段话</button></section>',
      )
    return `<article id="${name}">${html}</article>`
  })
  .join('\n')
fs.writeFileSync(
  'learn.html',
  fs.readFileSync('tools/course.template.html', 'utf8').replace('<!-- lessons -->', () => body),
)
