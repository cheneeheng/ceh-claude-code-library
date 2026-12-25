import { atom, read, update } from 'claude-code'
import type { Register } from 'claude-code'

import type { SectionId } from '../types'
import { eventLine, words } from './event-line'
import { split } from './split-summary'
import { takeDecisions } from './take-decisions'

const open = atom({ plugin: 'ceh-every-session', key: 'open' } as const, [] as SectionId[])
const picked = atom({ plugin: 'ceh-every-session', key: 'picked' } as const, {} as Record<string, number>)
const showAll = atom({ plugin: 'ceh-every-session', key: 'showAll' } as const, false)

// A footer mode label, not $.ui.status: the engine draws a status with a warning mark.
const FOLDED = 'folded replies (mod)'

export const register: Register = on => {
  on('session.start', async ($, e, next) => {
    await $.command.register({
      name: 'details',
      description: 'Fold or unfold the details under summaries: /details on|off',
    })

    return next(e)
  })

  on('command.run', { command: 'details' }, async ($, e) => {
    const arg = e.args.trim()
    const isAll = arg === 'on' ? true : arg === 'off' ? false : !(await read($, showAll))
    await update($, showAll, () => isAll)

    return { text: isAll ? 'Details shown under summaries.' : 'Details folded under summaries.' }
  })

  on('ui.render', { component: 'SessionMode' }, async ($, e, next) =>
    (await read($, showAll)) ? next(e) : next({ ...e, props: { modes: [...e.props.modes, FOLDED] } }),
  )

  on('ui.render', { component: 'AssistantMessage' }, async ($, e, next) => {
    const { rest, decisions } = takeDecisions(e.props.text)
    const isAll = await read($, showAll)
    const parts = split(rest)
    // An orchestrator's event line: a reply of that one line, or the last line above its cards.
    const above = parts ? [] : rest.trim().split('\n')
    const event = above.length === 1 || decisions.length > 0 ? eventLine(above.at(-1) ?? '') : null
    if (!parts && !event && decisions.length === 0) return next(e)
    const lead = (event ? above.slice(0, -1) : above).join('\n').trim()

    const opened = await read($, open)
    const picks = await read($, picked)
    const { Box, Button, Markdown, Text } = $.ui.resolve(e)
    const decisionId = (index: number) => `${e.requestId}#d${index}`
    // A listed fold is the exception to the mode: open when folding, folded under /details on.
    const toggle = (id: SectionId) =>
      update($, open, list => (list.includes(id) ? list.filter(one => one !== id) : [...list, id]))
    // A one-line title drawn as `Text` spans, since a Button takes no Markdown:
    // each `code` span in the color a reply draws inline code in. An unpaired
    // backtick leaves the line as written.
    const inline = (line: string) => {
      const parts = line.split('`')
      return parts.length % 2 === 0
        ? line
        : parts.map((part, at) => (at % 2 ? <Text color="permission">{part}</Text> : part))
    }

    // Cards with a handle come in separate replies, so their line is added to the
    // prompt box, over an earlier line about the same name, and the draft stays.
    const addLine = async (name: string, line: string) => {
      const { text } = await $.prompt.read()
      const kept = text.split('\n').filter(one => !one.startsWith(`${name}: `) && one !== `${name}?`)
      await $.prompt.fill({ text: [kept.join('\n').trimEnd(), line].filter(Boolean).join('\n') })
    }

    // A line drawn word by word in a wrapping row, since `Text` takes no press:
    // each worker name or handle in it is a Button that fills `<name>?`. In a
    // card's title (`isTitle`) a handle asks about its worker, as the options
    // below already answer the decision.
    const row = (line: string, id: string, isTitle: boolean) => {
      let count = 0
      return words(line).map(pieces => (
        <Box flexDirection="row">
          {pieces.map(({ kind, text }) => {
            if (kind === 'code') return <Text color="permission">{text}</Text>
            if (kind === 'text') return <Text bold={isTitle}>{text}</Text>
            const name = isTitle ? text.split('.')[0]! : text
            return (
              <Box flexDirection="row">
                <Button key={`${id}${count++}`} plain onPress={() => addLine(name, `${name}?`)}>
                  <Text bold={isTitle} underline>
                    {name}
                  </Text>
                </Button>
                {name !== text && <Text bold>{text.slice(name.length)}</Text>}
              </Box>
            )
          })}
        </Box>
      ))
    }

    // A pick fills the prompt box, unsent, so the person can add to it or pick
    // again before pressing Enter. Only numbers go in, since the reply above
    // already holds the question and options. A block with a handle adds
    // `<handle>: <option>`. One without fills in every pick of this reply: the
    // option number alone, or `<decision>: <option>` when the reply has several.
    const pick = async (index: number, option: number) => {
      const now = { ...picks, [decisionId(index)]: option }
      await update($, picked, all => ({ ...all, [decisionId(index)]: option }))
      const handle = decisions[index]?.handle
      if (handle) return addLine(handle, `${handle}: ${option + 1}`)
      const answers = decisions.flatMap((decision, at) => {
        const chosen = now[decisionId(at)]
        if (chosen === undefined) return []
        const label = decision.handle ?? (decisions.length > 1 ? at + 1 : undefined)
        return [label === undefined ? `${chosen + 1}` : `${label}: ${chosen + 1}`]
      })
      await $.prompt.fill({ text: answers.join('\n') })
    }

    // A terminal draws a border mid-cell, so stacked boxes already look apart there. Other
    // surfaces draw it on the box's edge, where two boxes with no gap touch.
    return (
      <Box flexDirection="column" gap={e.surface === 'terminal' ? 0 : 1}>
        {/* A boolean, since an empty string would be a child of its own, with a gap below it. */}
        {lead !== '' && <Markdown text={lead} />}
        {event && (
          <Box flexDirection="row" flexWrap="wrap" columnGap={1}>
            <Text bold color={event.color}>
              {event.word}
            </Text>
            {row(event.rest, `${e.requestId}#e`, false)}
          </Box>
        )}
        {!!parts?.lead && <Markdown text={parts.lead} />}
        {parts && (
          <Box key={`${e.requestId}#s`} flexDirection="column" borderStyle="round" borderDimColor paddingX={1}>
            <Text bold>Summary</Text>
            <Box paddingLeft={2}>
              <Markdown text={parts.summary} />
            </Box>
          </Box>
        )}
        {parts?.sections.map((section, index) => {
          const id = `${e.requestId}#${index}`
          const isOpen = isAll !== opened.includes(id)

          // A list, not a `<>`: that draws as a Box of its own, and the gap above misses what is in it.
          return [
            <Box flexDirection="column" borderStyle="round" borderDimColor paddingX={1}>
              {/* Never a Client with a pointer listener: one turns on pixel mouse reports for the
                  whole terminal, and VS Code's rounded cell height then shifts every click. */}
              <Button key={id} plain onPress={() => toggle(id)}>
                <Text dimColor>{isOpen ? '▾' : '▸'}</Text> {section.number && `${section.number} `}
                <Text bold={isOpen}>{inline(section.topic)}</Text>
              </Button>
              {isOpen && (
                <Box paddingLeft={2}>
                  <Markdown text={section.body.trim()} />
                </Box>
              )}
            </Box>,
            section.after.trim() !== '' && (
              <Box key={`${id}a`} flexDirection="column" borderStyle="round" borderDimColor paddingX={1}>
                <Text bold>Notes</Text>
                <Box paddingLeft={2}>
                  <Markdown text={section.after.trim()} />
                </Box>
              </Box>
            ),
          ]
        })}
        {decisions.map((decision, index) => {
          const id = decisionId(index)
          const chosen = picks[id]
          const isOpen = isAll !== opened.includes(id)
          // The context lines of a card: quoted (`> _About:_ ...`), or plain under a handle, as an
          // older plugin version writes them. A plain note with no handle stays one dimmed line.
          const isFolding = decision.note.length > 0 && (!!decision.handle || decision.note[0]!.startsWith('>'))

          return (
            <Box flexDirection="column" borderStyle="round" borderDimColor paddingX={1}>
              {decision.handle ? (
                <Box key={`${id}t`} flexDirection="row" flexWrap="wrap" columnGap={1}>
                  {row(`Decision ${decision.handle}: ${decision.question}`, `${id}t`, true)}
                </Box>
              ) : (
                <Text bold>
                  {decisions.length > 1 ? `Decision ${index + 1}: ` : 'Decision: '}
                  {inline(decision.question)}
                </Text>
              )}
              {!isFolding && decision.note.length > 0 && (
                <Text dimColor>{inline(decision.note.join(' '))}</Text>
              )}
              {isFolding && (
                <Button key={id} plain onPress={() => toggle(id)}>
                  <Text dimColor>{isOpen ? '▾' : '▸'}</Text> About this decision
                </Button>
              )}
              {isFolding && isOpen && (
                <Box flexDirection="column" paddingLeft={2} marginBottom={1}>
                  {/* One Markdown per line, since one block may join single line breaks. */}
                  {decision.note.map(line => (
                    <Markdown text={line} />
                  ))}
                </Box>
              )}
              {decision.options.map((option, at) => (
                <Button key={`${decisionId(index)}o${at}`} plain onPress={() => pick(index, at)}>
                  <Text dimColor={chosen !== at}>{chosen === at ? '●' : '○'}</Text> {at + 1}.{' '}
                  {inline(option)}
                </Button>
              ))}
            </Box>
          )
        })}
      </Box>
    )
  })
}
