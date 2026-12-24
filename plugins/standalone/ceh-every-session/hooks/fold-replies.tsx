import { atom, read, update } from 'claude-code'
import type { Register } from 'claude-code'

import type { SectionId } from '../types'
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
    if (!parts && decisions.length === 0) return next(e)

    const opened = await read($, open)
    const picks = await read($, picked)
    const { Box, Button, Markdown, Text } = $.ui.resolve(e)
    const decisionId = (index: number) => `${e.requestId}#d${index}`
    // A one-line title drawn as `Text` spans, since a Button takes no Markdown:
    // each `code` span in the color a reply draws inline code in. An unpaired
    // backtick leaves the line as written.
    const inline = (line: string) => {
      const parts = line.split('`')
      return parts.length % 2 === 0
        ? line
        : parts.map((part, at) => (at % 2 ? <Text color="permission">{part}</Text> : part))
    }

    // A pick fills the prompt box with every pick of this reply, unsent, so the
    // person can add to it or pick again before pressing Enter. Only numbers go
    // in, since the reply above already holds the question and options: the
    // option number alone, or `<decision>: <option>` when the reply has several.
    const pick = async (index: number, option: number) => {
      const now = { ...picks, [decisionId(index)]: option }
      await update($, picked, all => ({ ...all, [decisionId(index)]: option }))
      const answers = decisions.flatMap((_, at) => {
        const chosen = now[decisionId(at)]
        if (chosen === undefined) return []
        return [decisions.length > 1 ? `${at + 1}: ${chosen + 1}` : `${chosen + 1}`]
      })
      await $.prompt.fill({ text: answers.join('\n') })
    }

    // A terminal draws a border mid-cell, so stacked boxes already look apart there. Other
    // surfaces draw it on the box's edge, where two boxes with no gap touch.
    return (
      <Box flexDirection="column" gap={e.surface === 'terminal' ? 0 : 1}>
        {!parts && rest.trim() && <Markdown text={rest.trim()} />}
        {parts?.lead && <Markdown text={parts.lead} />}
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
          // A listed topic is the exception to the mode: open when folding, folded under /details on.
          const isListed = opened.includes(id)
          const isOpen = isAll !== isListed
          const toggle = () =>
            update($, open, list => (isListed ? list.filter(one => one !== id) : [...list, id]))

          return (
            <>
              <Box flexDirection="column" borderStyle="round" borderDimColor paddingX={1}>
                {/* Never a Client with a pointer listener: one turns on pixel mouse reports for the
                    whole terminal, and VS Code's rounded cell height then shifts every click. */}
                <Button key={id} plain onPress={toggle}>
                  <Text dimColor>{isOpen ? '▾' : '▸'}</Text> {section.number && `${section.number} `}
                  <Text bold={isOpen}>{inline(section.topic)}</Text>
                </Button>
                {isOpen && (
                  <Box paddingLeft={2}>
                    <Markdown text={section.body.trim()} />
                  </Box>
                )}
              </Box>
              {section.after.trim() && (
                <Box key={`${id}a`} flexDirection="column" borderStyle="round" borderDimColor paddingX={1}>
                  <Text bold>Notes</Text>
                  <Box paddingLeft={2}>
                    <Markdown text={section.after.trim()} />
                  </Box>
                </Box>
              )}
            </>
          )
        })}
        {decisions.map((decision, index) => {
          const chosen = picks[decisionId(index)]

          return (
            <Box flexDirection="column" borderStyle="round" borderDimColor paddingX={1}>
              <Text bold>
                {decisions.length > 1 ? `Decision ${index + 1}: ` : 'Decision: '}
                {inline(decision.question)}
              </Text>
              {decision.note && <Text dimColor>{inline(decision.note)}</Text>}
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
