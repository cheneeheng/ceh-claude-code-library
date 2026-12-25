import type { On } from 'claude-code'
import { expect, test } from 'claude-code/testing'

const REPLY = [
  '1. **Alpha** · _done_',
  '   Did alpha.',
  '2. **Beta** · _done_',
  '   Did beta.',
  '',
  '---',
  '',
  '**Alpha**',
  '',
  '- alpha detail',
  '',
  '**Beta**',
  '',
  '- beta detail',
].join('\n')

const DECISIONS = [
  '**Decision: Which store?**',
  '',
  '1. Postgres (recommended)',
  '2. SQLite',
  '',
  '**Decision: Which port?**',
  '',
  '1. 8080',
  '2. 3000',
].join('\n')

const message = (text: string) => ({
  plugin: 'ceh-every-session',
  component: 'AssistantMessage' as const,
  requestId: 'reply-1',
  props: { text, isFirstOfReply: true },
})

const details = (args: string) => ({
  command: 'details',
  args,
  origin: { kind: 'composer' as const },
  presentation: { isFullscreen: false, columns: 120 },
})

// Stands for the engine's own drawing of a reply, beneath the plugin.
const engineDraws = (on: On) =>
  on('ui.render', { component: 'AssistantMessage' }, ($, e) => {
    const { Text } = $.ui.resolve(e)

    return <Text>{e.props.text}</Text>
  })

test('a reply with a summary list folds each topic, a desktop behind its own button', async $ => {
  const ui = await $.ui.mount({ surface: 'desktop', ...message(REPLY) })
  const summary = await ui.find({ type: 'Markdown', text: /^1\. \*\*Alpha\*\*/ })
  expect(summary?.text).toMatch(/Did beta\.$/)
  expect((await ui.find({ key: 'reply-1#s' }))?.text).toMatch(/^Summary\s*1\. \*\*Alpha\*\*[\s\S]*Did beta\.$/)
  expect(await ui.find({ text: /alpha detail/ })).toBeUndefined()
  expect((await ui.find({ key: 'reply-1#0' }))?.text).toMatch(/▸ 1 Alpha/)

  await ui.press({ key: 'reply-1#0' })
  expect(await ui.find({ text: /alpha detail/ })).toBeDefined()
  expect(await ui.find({ text: /beta detail/ })).toBeUndefined()

  await ui.press({ key: 'reply-1#0' })
  expect(await ui.find({ text: /alpha detail/ })).toBeUndefined()
  await ui.unmount()
})

test('in a terminal a topic title is a Button, since a Client switches the mouse to pixel reports', async $ => {
  const ui = await $.ui.mount({ surface: 'terminal', ...message(REPLY) })
  expect(await ui.find({ type: 'Client' })).toBeUndefined()
  expect((await ui.find({ key: 'reply-1#s' }))?.text).toMatch(/^Summary\s*1\. \*\*Alpha\*\*[\s\S]*Did beta\.$/)
  expect(await ui.find({ text: /alpha detail/ })).toBeUndefined()
  expect((await ui.find({ key: 'reply-1#0' }))?.text).toMatch(/▸ 1 Alpha/)

  await ui.press({ key: 'reply-1#0' })
  expect(await ui.find({ text: /alpha detail/ })).toBeDefined()
  expect(await ui.find({ text: /beta detail/ })).toBeUndefined()
  expect((await ui.find({ key: 'reply-1#0' }))?.text).toMatch(/▾ 1 Alpha/)

  await ui.press({ key: 'reply-1#0' })
  expect(await ui.find({ text: /alpha detail/ })).toBeUndefined()
  await ui.unmount()
})

test('a lead-in line before the summary list shows as is, and the topics still fold', async $ => {
  const ui = await $.ui.mount({ surface: 'terminal', ...message(`I agree, with one caveat.\n\n${REPLY}`) })
  expect(await ui.find({ type: 'Markdown', text: /^I agree, with one caveat\.$/ })).toBeDefined()
  expect(await ui.find({ type: 'Markdown', text: /^1\. \*\*Alpha\*\*/ })).toBeDefined()
  expect(await ui.find({ text: /alpha detail/ })).toBeUndefined()
  expect((await ui.find({ key: 'reply-1#0' }))?.text).toMatch(/▸ 1 Alpha/)
  await ui.unmount()
})

test('a reply with two paragraphs before its summary list is drawn whole by the engine', async ($, on) => {
  engineDraws(on)
  const ui = await $.ui.mount({ surface: 'terminal', ...message(`First point.\n\nSecond point.\n\n${REPLY}`) })
  expect(await ui.find({ type: 'Button' })).toBeUndefined()
  await ui.unmount()
})

test('closing text below a --- line shows open in its own Notes box, outside its fold', async $ => {
  const reply = `${REPLY}\n\nA beta note.\n  continued beta line\n\n---\n\nDo you want me to go on?\n\nTests: 3 of 3 pass.`
  const ui = await $.ui.mount({ surface: 'terminal', ...message(reply) })
  expect((await ui.find({ key: 'reply-1#1a' }))?.text).toMatch(/^Notes\s*Do you want me to go on\?\s+Tests: 3 of 3 pass\./)
  expect(await ui.find({ text: /continued beta line/ })).toBeUndefined()

  await ui.press({ key: 'reply-1#1' })
  const beta = await ui.find({ type: 'Markdown', text: /beta detail/ })
  expect(beta?.text).toMatch(/continued beta line/)
  expect(beta?.text).not.toMatch(/Do you want/)
  await ui.unmount()
})

test('a code block and the bullets after it stay inside their fold', async $ => {
  const reply = REPLY.replace('- alpha detail', '```\ntree/\n  **leaf**\n```\n\n- alpha detail')
  const ui = await $.ui.mount({ surface: 'terminal', ...message(reply) })
  expect(await ui.find({ text: /alpha detail/ })).toBeUndefined()
  expect(await ui.find({ text: /tree\// })).toBeUndefined()

  await ui.press({ key: 'reply-1#0' })
  const alpha = await ui.find({ type: 'Markdown', text: /tree\// })
  expect(alpha?.text).toMatch(/\*\*leaf\*\*[\s\S]*alpha detail/)
  expect(await ui.find({ key: 'reply-1#1' })).toBeDefined()
  await ui.unmount()
})

test('paragraphs, tables, and bullets after them all stay inside their fold', async $ => {
  const body = 'Where they differ:\n\n| Run | Found |\n| --- | ----- |\n| a   | 6/6   |\n\n- after the table\n\nA last note.'
  const reply = REPLY.replace('- alpha detail', `- alpha detail\n\n${body}`)
  const ui = await $.ui.mount({ surface: 'terminal', ...message(reply) })
  expect(await ui.find({ text: /Where they differ|after the table|A last note/ })).toBeUndefined()

  await ui.press({ key: 'reply-1#0' })
  const alpha = await ui.find({ type: 'Markdown', text: /alpha detail/ })
  expect(alpha?.text).toMatch(/Where they differ[\s\S]*\| a +\| 6\/6[\s\S]*after the table[\s\S]*A last note/)
  await ui.unmount()
})

test('decision blocks become options, and a pick fills the prompt box with every pick as numbers',async ($, on) => {
  const filled: string[] = []
  on('prompt.fill', (_$, e) => {
    filled.push(e.text)
    return { isFilled: true }
  })
  const ui = await $.ui.mount({ surface: 'terminal', ...message(`${REPLY}\n\n${DECISIONS}`) })
  expect(await ui.find({ type: 'Text', text: 'Decision 1: Which store?' })).toBeDefined()
  expect(await ui.find({ key: 'reply-1#1' })).toBeDefined()

  await ui.press({ key: 'reply-1#d0o0' })
  expect(filled.at(-1)).toBe('1: 1')
  expect((await ui.find({ key: 'reply-1#d0o0' }))?.text).toMatch(/● 1\. Postgres/)

  await ui.press({ key: 'reply-1#d1o1' })
  expect(filled.at(-1)).toBe('1: 1\n2: 2')
  await ui.unmount()
})

test('a pick in a reply with one decision fills the prompt box with the option number alone', async ($, on) => {
  const filled: string[] = []
  on('prompt.fill', (_$, e) => {
    filled.push(e.text)
    return { isFilled: true }
  })
  const ui = await $.ui.mount({ surface: 'terminal', ...message(`${REPLY}\n\n${DECISIONS.split('\n\n**')[0]}`) })
  expect(await ui.find({ type: 'Text', text: 'Decision: Which store?' })).toBeDefined()
  await ui.press({ key: 'reply-1#d0o1' })
  expect(filled.at(-1)).toBe('2')
  await ui.unmount()
})

test('numbered decision blocks draw their number beside the question and fill the same number', async ($, on) => {
  const filled: string[] = []
  on('prompt.fill', (_$, e) => {
    filled.push(e.text)
    return { isFilled: true }
  })
  const numbered = DECISIONS.replace('Decision: Which store', 'Decision 1: Which store').replace(
    'Decision: Which port',
    'Decision 2: Only if you answer 1 to question 1: Which port',
  )
  const ui = await $.ui.mount({ surface: 'terminal', ...message(`${REPLY}\n\n${numbered}`) })
  expect(await ui.find({ type: 'Text', text: 'Decision 1: Which store?' })).toBeDefined()
  expect(await ui.find({ type: 'Text', text: 'Decision 2: Only if you answer 1 to question 1: Which port?' })).toBeDefined()

  await ui.press({ key: 'reply-1#d1o0' })
  expect(filled.at(-1)).toBe('2: 1')
  await ui.unmount()
})

test('blocks numbered out of order or not at all draw and fill by their position', async ($, on) => {
  const filled: string[] = []
  on('prompt.fill', (_$, e) => {
    filled.push(e.text)
    return { isFilled: true }
  })
  const swapped = DECISIONS.replace('Decision: Which store', 'Decision 2: Which store')
  const ui = await $.ui.mount({ surface: 'terminal', ...message(`${REPLY}\n\n${swapped}`) })
  expect(await ui.find({ type: 'Text', text: 'Decision 1: Which store?' })).toBeDefined()
  expect(await ui.find({ type: 'Text', text: 'Decision 2: Which port?' })).toBeDefined()

  await ui.press({ key: 'reply-1#d0o1' })
  expect(filled.at(-1)).toBe('1: 2')
  await ui.unmount()
})

test('backticks in a topic, a question, or an option draw as code, with no backticks shown', async $ => {
  const reply = `${REPLY.replaceAll('Alpha', '`alpha.sh` hook')}\n\n**Decision: Keep \`alpha.sh\`?**\n\n1. Yes, keep \`alpha.sh\` (recommended)\n2. No`
  const ui = await $.ui.mount({ surface: 'terminal', ...message(reply) })
  for (const key of ['reply-1#0', 'reply-1#d0o0']) {
    const found = await ui.find({ key })
    expect(found?.text).toMatch(/alpha\.sh/)
    expect(found?.text).not.toMatch(/`/)
  }
  const spans = await ui.findAll({ type: 'Text', text: 'alpha.sh' })
  const code = spans.filter(one => one.props.color === 'permission')
  expect(code.map(one => one.text)).toEqual(['alpha.sh', 'alpha.sh', 'alpha.sh'])
  await ui.unmount()
})

test('a sentence after a question on its line shows under the question, and every block keeps its options', async $ => {
  const noted = DECISIONS.replace('**Decision: Which port?**', '**Decision: Which port?** Picking one starts a worker on opus.')
  const ui = await $.ui.mount({ surface: 'terminal', ...message(`${REPLY}\n\n${noted}`) })
  expect(await ui.find({ key: 'reply-1#d0o0' })).toBeDefined()
  expect(await ui.find({ key: 'reply-1#d1o1' })).toBeDefined()
  expect(await ui.find({ type: 'Text', text: 'Decision 2: Which port?' })).toBeDefined()
  expect(await ui.find({ type: 'Text', text: 'Picking one starts a worker on opus.' })).toBeDefined()
  await ui.unmount()
})

test('a sentence on its own line under a question shows under the question, with the options below', async $ => {
  const noted = DECISIONS.replace('**Decision: Which port?**', '**Decision: Which port?**\nPicking one starts a worker on opus.')
  const ui = await $.ui.mount({ surface: 'terminal', ...message(`${REPLY}\n\n${noted}`) })
  expect(await ui.find({ key: 'reply-1#d1o1' })).toBeDefined()
  expect(await ui.find({ type: 'Text', text: 'Decision 2: Which port?' })).toBeDefined()
  expect(await ui.find({ type: 'Text', text: 'Picking one starts a worker on opus.' })).toBeDefined()
  await ui.unmount()
})

test('text after the last option is not taken into a question, so the blocks stay text', async ($, on) => {
  engineDraws(on)
  const ui = await $.ui.mount({ surface: 'terminal', ...message(`${DECISIONS}\n\nPicking one starts a worker on opus.`) })
  expect(await ui.find({ type: 'Button' })).toBeUndefined()
  await ui.unmount()
})

test('a decision line in the middle of a reply stays text', async ($, on) => {
  engineDraws(on)
  const ui = await $.ui.mount({ surface: 'terminal', ...message(`Intro.\n\n${DECISIONS}\n\nMore text.`) })
  expect(await ui.find({ type: 'Button' })).toBeUndefined()
  await ui.unmount()
})

test('a numbered list without a status is not a summary and is drawn whole', async ($, on) => {
  engineDraws(on)
  const ui = await $.ui.mount({ surface: 'terminal', ...message('1. **Install** the CLI\n2. **Run** it\n\n**Install**\n\n- detail') })
  expect(await ui.find({ type: 'Button' })).toBeUndefined()
  await ui.unmount()
})

test('a summary item with text between its topic and the middle dot still folds, keeping its number', async $ => {
  const reply = REPLY.replace('1. **Alpha** · _done_', '1. **Alpha** (worker w98, task t1) · _done, your call_')
  const ui = await $.ui.mount({ surface: 'terminal', ...message(reply) })
  expect(await ui.find({ text: /alpha detail/ })).toBeUndefined()
  expect((await ui.find({ key: 'reply-1#0' }))?.text).toMatch(/▸ 1 Alpha/)
  await ui.unmount()
})

test('a summary item with text before its bold topic still folds, keeping its number and the first bold text as topic', async $ => {
  const reply = REPLY.replace('1. **Alpha** · _done_', '1. Worker w98: **Alpha** and **more** · _done_')
  const ui = await $.ui.mount({ surface: 'terminal', ...message(reply) })
  expect(await ui.find({ text: /alpha detail/ })).toBeUndefined()
  expect((await ui.find({ key: 'reply-1#0' }))?.text).toMatch(/▸ 1 Alpha/)
  await ui.unmount()
})

test('a numbered list with bold text and a middle dot but no emphasised status is drawn whole', async ($, on) => {
  engineDraws(on)
  const ui = await $.ui.mount({ surface: 'terminal', ...message('1. **Install** the CLI · takes a minute\n2. **Run** it\n\n**Install**\n\n- detail') })
  expect(await ui.find({ type: 'Button' })).toBeUndefined()
  await ui.unmount()
})

test('a reply with no summary list is drawn whole by the engine', async ($, on) => {
  engineDraws(on)
  const ui = await $.ui.mount({ surface: 'terminal', ...message('Just a short answer.') })
  expect(await ui.find({ type: 'Text', text: /Just a short answer/ })).toBeDefined()
  expect(await ui.find({ type: 'Button' })).toBeUndefined()
  await ui.unmount()
})

test('/details on boxes the summary and opens every topic, /details off folds again', async $ => {
  await $.command.run(details('on'))
  const shown = await $.ui.mount({ surface: 'terminal', ...message(REPLY) })
  expect(await shown.find({ key: 'reply-1#s' })).toBeDefined()
  expect(await shown.find({ text: /beta detail/ })).toBeDefined()
  expect((await shown.find({ key: 'reply-1#1' }))?.text).toMatch(/▾ 2 Beta/)

  await shown.press({ key: 'reply-1#1' })
  expect(await shown.find({ text: /beta detail/ })).toBeUndefined()
  await shown.unmount()

  await $.command.run(details('off'))
  const folded = await $.ui.mount({ surface: 'terminal', ...message(REPLY) })
  // Alpha was never pressed, so it folds again. Beta keeps the press made while details were on.
  expect((await folded.find({ key: 'reply-1#0' }))?.text).toMatch(/▸ 1 Alpha/)
  expect(await folded.find({ text: /alpha detail/ })).toBeUndefined()
  await folded.unmount()
})

test('panels stand one row apart where borders touch, and stay as they are in a terminal', async $ => {
  const reply = `${REPLY}\n\n---\n\nA closing note.\n\n${DECISIONS}`
  const gaps: Record<string, unknown> = {}
  for (const surface of ['desktop', 'mobile', 'vscode', 'terminal'] as const) {
    const ui = await $.ui.mount({ surface, ...message(reply) })
    const stack = await ui.find({ type: 'Box', text: /^Summary[\s\S]*Alpha[\s\S]*Notes[\s\S]*Decision 2/ })
    gaps[surface] = stack?.props.gap
    // Summary, two topics, Notes and two decisions: a panel nested deeper would miss the gap.
    expect(stack?.children).toHaveLength(6)
    await ui.unmount()
  }
  expect(gaps).toEqual({ desktop: 1, mobile: 1, vscode: 1, terminal: 0 })
})

test('every neighbouring panel has a gap, open or folded: topic, Notes and decision on both sides', async $ => {
  const notes = '\n\n---\n\nA note.'
  // Each reply with the first word of every child of the spaced Box, in order.
  const replies: [string, string[]][] = [
    [`${REPLY}${notes}\n\n${DECISIONS}`, ['Summary', 'Alpha', 'Beta', 'Notes', 'Decision', 'Decision']],
    [`${REPLY.replace('- alpha detail', `- alpha detail${notes}`)}\n\n${DECISIONS}`, ['Summary', 'Alpha', 'Notes', 'Beta', 'Decision', 'Decision']],
    [`Intro.\n\n${REPLY}${notes}`, ['Intro', 'Summary', 'Alpha', 'Beta', 'Notes']],
    [`Intro.\n\n${DECISIONS}`, ['Intro', 'Decision', 'Decision']],
  ]
  for (const mode of ['off', 'on']) {
    await $.command.run(details(mode))
    for (const surface of ['desktop', 'mobile', 'vscode'] as const) {
      for (const [reply, order] of replies) {
        const ui = await $.ui.mount({ surface, ...message(reply) })
        const [stack] = await ui.findAll({ type: 'Box' })
        expect(stack?.props.gap).toBe(1)
        // The gap reaches direct children only, so no child may hold two panels, and none may be ''.
        const drawn = stack!.children.map(child => {
          const json = JSON.stringify(child)
          const panels = json.split('"borderStyle"').length - 1
          const title = /Intro|Summary|Notes|Decision|Alpha(?=")|Beta(?=")/.exec(json)?.[0] ?? ''
          return panels > 1 ? `${title} and ${panels - 1} more` : title
        })
        expect(drawn).toEqual(order)
        await ui.unmount()
      }
    }
  }
})

const CARD = [
  'Reported: w182 (catalog check) is done. Waiting: w174.1, w182.2.',
  '',
  '**Decision w182.2: Keep `a b.md` beside w174 for now?**',
  'About: the old file.',
  'Example: a reader opens both.',
  '',
  'Waits on it: the landing.',
  '',
  '1. Keep it (recommended)',
  '2. Delete it',
].join('\n')

// Stands for the prompt box the plugin reads back and fills.
const promptBox = (on: On, draft = '') => {
  const box = { text: draft }
  on('prompt.read', () => ({ value: { text: box.text, cursor: box.text.length } }))
  on('prompt.fill', (_$, e) => {
    box.text = e.text
    return { isFilled: true }
  })

  return box
}

test('a handle titles its block, and a press fills the handle and the option number', async ($, on) => {
  const box = promptBox(on)
  const ui = await $.ui.mount({ surface: 'terminal', ...message(CARD) })
  expect((await ui.find({ key: 'reply-1#d0t' }))?.text.replace(/\s+/g, '')).toBe('Decisionw182.2:Keepab.mdbesidew174fornow?')
  await ui.press({ key: 'reply-1#d0o1' })
  expect(box.text).toBe('w182.2: 2')
  expect((await ui.find({ key: 'reply-1#d0o1' }))?.text).toMatch(/● 2\. Delete it/)
  await ui.unmount()
})

test('the lines of a card with a handle fold, one line each, and /details on opens them', async $ => {
  const ui = await $.ui.mount({ surface: 'terminal', ...message(CARD) })
  expect(await ui.find({ text: /the old file/ })).toBeUndefined()
  expect((await ui.find({ key: 'reply-1#d0' }))?.text).toMatch(/▸ About this decision/)

  await ui.press({ key: 'reply-1#d0' })
  for (const line of ['About: the old file.', 'Example: a reader opens both.', 'Waits on it: the landing.'])
    expect(await ui.find({ type: 'Markdown', text: line })).toBeDefined()
  await ui.press({ key: 'reply-1#d0' })
  expect(await ui.find({ text: /the old file/ })).toBeUndefined()
  await ui.unmount()

  await $.command.run(details('on'))
  const shown = await $.ui.mount({ surface: 'terminal', ...message(CARD) })
  expect(await shown.find({ type: 'Markdown', text: 'About: the old file.' })).toBeDefined()
  await shown.unmount()
})

const QUOTED = ['> _About:_ the old file.', '> _Example:_ a reader opens both.', '> _Waits on it:_ the landing.']
const QUOTED_CARD = ['**Decision w182.2: Keep it?**', '', ...QUOTED, '', '1. Keep it (recommended)', '2. Delete it'].join('\n')
// Sessions on an older plugin version still write the plain form.
const plain = (text: string) => text.replace(/^> _(.+):_/gm, '$1:')

for (const [form, card, lines] of [
  ['the quoted form', QUOTED_CARD, QUOTED],
  ['the older plain form', plain(QUOTED_CARD), QUOTED.map(plain)],
] as const)
  test(`a card in ${form} draws its context lines apart from its options`, async ($, on) => {
    const box = promptBox(on)
    const ui = await $.ui.mount({ surface: 'terminal', ...message(card) })
    // The box around the context lines, with an empty row between it and the first option.
    const context = async () => (await ui.findAll({ type: 'Box' })).find(one => one.props.marginBottom === 1)
    expect(await context()).toBeUndefined()
    await ui.press({ key: 'reply-1#d0' })
    expect((await context())?.children.length).toBe(3)
    for (const line of lines) expect(await ui.find({ type: 'Markdown', text: line })).toBeDefined()

    expect((await ui.find({ key: 'reply-1#d0o0' }))?.text).toMatch(/1\. Keep it \(recommended\)/)
    await ui.press({ key: 'reply-1#d0o1' })
    expect(box.text).toBe('w182.2: 2')
    await ui.unmount()
  })

test('a block with no handle folds its context lines like a card, and one without them has no fold', async ($, on) => {
  const box = promptBox(on)
  const explained = QUOTED_CARD.replace(' w182.2', '')
  const ui = await $.ui.mount({ surface: 'terminal', ...message(`${explained}\n\n**Decision: Which port?**\nIt is public.\n\n1. 8080\n2. 3000`) })
  expect(await ui.find({ text: /_About:_/ })).toBeUndefined()
  expect((await ui.find({ key: 'reply-1#d0' }))?.text).toMatch(/▸ About this decision/)
  await ui.press({ key: 'reply-1#d0' })
  for (const line of QUOTED) expect(await ui.find({ type: 'Markdown', text: line })).toBeDefined()

  expect(await ui.find({ key: 'reply-1#d1' })).toBeUndefined()
  expect((await ui.find({ type: 'Text', text: 'It is public.' }))?.props.dimColor).toBe(true)
  await ui.press({ key: 'reply-1#d0o1' })
  await ui.press({ key: 'reply-1#d1o0' })
  expect(box.text).toBe('1: 2\n2: 1')
  await ui.unmount()
})

test('a card with a handle and no lines has no fold', async $ => {
  const ui = await $.ui.mount({ surface: 'terminal', ...message('**Decision w4.1: Land it?**\n\n1. Land\n2. Close') })
  expect(await ui.find({ key: 'reply-1#d0o0' })).toBeDefined()
  expect(await ui.find({ key: 'reply-1#d0' })).toBeUndefined()
  await ui.unmount()
})

test('presses on cards of two replies add up, replace their own line, and keep the draft', async ($, on) => {
  const box = promptBox(on, 'w9: add a column')
  const first = await $.ui.mount({ surface: 'terminal', ...message(CARD) })
  const second = await $.ui.mount({
    surface: 'terminal',
    ...message(CARD.replaceAll('w182.2', 'w174.1')),
    requestId: 'reply-2',
  })
  await first.press({ key: 'reply-1#d0o0' })
  await second.press({ key: 'reply-2#d0o1' })
  await first.press({ key: 'reply-1#d0o1' })
  expect(box.text).toBe('w9: add a column\nw174.1: 2\nw182.2: 2')
  await first.unmount()
  await second.unmount()
})

test('a block with a handle beside one without: the second keeps its position number', async ($, on) => {
  const box = promptBox(on)
  const ui = await $.ui.mount({ surface: 'terminal', ...message(`${CARD}\n\n**Decision: Which port?**\n\n1. 8080\n2. 3000`) })
  expect(await ui.find({ type: 'Text', text: 'Decision 2: Which port?' })).toBeDefined()
  await ui.press({ key: 'reply-1#d0o0' })
  await ui.press({ key: 'reply-1#d1o1' })
  expect(box.text).toBe('w182.2: 1\n2: 2')
  await ui.unmount()
})

test('a malformed handle is no decision block', async ($, on) => {
  engineDraws(on)
  const ui = await $.ui.mount({ surface: 'terminal', ...message('**Decision w1.0: Which?**\n\n1. A\n2. B') })
  expect(await ui.find({ type: 'Button' })).toBeUndefined()
  await ui.unmount()
})

test('an event line colours its first word by kind, and its handles and names fill a question', async ($, on) => {
  const box = promptBox(on)
  const line = 'Failed: landing of w182 at `a b.sh`, see docs/w9.md and hub-w7. Waiting: w174.1, w182.2.'
  const ui = await $.ui.mount({ surface: 'terminal', ...message(line) })
  expect((await ui.find({ type: 'Text', text: 'Failed:' }))?.props.color).toBe('error')
  expect((await ui.find({ type: 'Text', text: 'a b.sh' }))?.props.color).toBe('permission')
  const names = await ui.findAll({ type: 'Button' })
  expect(names.map(one => one.text)).toEqual(['w182', 'w174.1', 'w182.2'])

  await ui.press({ key: 'reply-1#e0' })
  expect(box.text).toBe('w182?')
  await ui.press({ key: 'reply-1#e1' })
  await ui.press({ key: 'reply-1#e2' })
  await ui.press({ key: 'reply-1#e2' })
  expect(box.text).toBe('w182?\nw174.1?\nw182.2?')
  await ui.unmount()
})

test('each first word has its colour', async $ => {
  const colors = {
    Started: 'suggestion',
    Reported: 'success',
    Merged: 'merged',
    Closed: 'inactive',
    Held: 'warning',
    'No change': 'inactive',
  }
  for (const [word, color] of Object.entries(colors)) {
    const ui = await $.ui.mount({ surface: 'terminal', ...message(`${word}: the job.`) })
    expect((await ui.find({ type: 'Text', text: `${word}:` }))?.props.color).toBe(color)
    await ui.unmount()
  }
})

test('the event line above a card is drawn as one, below a line of plain text', async $ => {
  const ui = await $.ui.mount({ surface: 'terminal', ...message(`Picking one starts a worker.\n\n${CARD}`) })
  expect(await ui.find({ type: 'Markdown', text: 'Picking one starts a worker.' })).toBeDefined()
  expect((await ui.find({ type: 'Text', text: 'Reported:' }))?.props.color).toBe('success')
  await ui.unmount()
})

test('a worker name in a card title fills a question about the worker', async ($, on) => {
  const box = promptBox(on)
  const ui = await $.ui.mount({ surface: 'terminal', ...message(CARD) })
  await ui.press({ key: 'reply-1#d0t0' })
  expect(box.text).toBe('w182?')
  await ui.press({ key: 'reply-1#d0t1' })
  expect(box.text).toBe('w182?\nw174?')
  await ui.unmount()
})

test('a one-line reply with another first word, and a longer reply, are drawn by the engine', async ($, on) => {
  engineDraws(on)
  for (const text of ['Done: w174.1 is settled.', 'Merged: the script.\n\nMore about w174.', 'merged: the script.']) {
    const ui = await $.ui.mount({ surface: 'terminal', ...message(text) })
    expect(await ui.find({ type: 'Text', text })).toBeDefined()
    expect(await ui.find({ type: 'Button' })).toBeUndefined()
    await ui.unmount()
  }
})

test('the footer shows a folded replies mode while folding is on', async ($, on) => {
  on('ui.render', { component: 'SessionMode' }, ($, e) => {
    const { Text } = $.ui.resolve(e)

    return <Text>{e.props.modes.join(' & ')}</Text>
  })
  const footer = {
    plugin: 'ceh-every-session',
    component: 'SessionMode' as const,
    requestId: 'modes',
    props: { modes: ['focus'] },
  }

  const folded = await $.ui.mount({ surface: 'terminal', ...footer })
  expect(await folded.find({ type: 'Text', text: 'focus & folded replies (mod)' })).toBeDefined()
  await folded.unmount()

  await $.command.run(details('on'))
  const shown = await $.ui.mount({ surface: 'terminal', ...footer })
  expect(await shown.find({ type: 'Text', text: 'focus' })).toBeDefined()
  expect(await shown.find({ type: 'Text', text: /folded replies/ })).toBeUndefined()
  await shown.unmount()
})
