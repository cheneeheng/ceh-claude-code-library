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
