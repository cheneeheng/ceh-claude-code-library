// The first words of an orchestrator's event line, each with the theme color it is drawn in. The
// words are the ones step 6 of ceh-session-orchestration's orchestrate-worker-sessions lists.
const COLORS = {
  'Started:': 'suggestion',
  'Reported:': 'success',
  'Merged:': 'merged',
  'Closed:': 'inactive',
  'Held:': 'warning',
  'Failed:': 'error',
  'No change:': 'inactive',
} as const

const FIRST = new RegExp(`^(${Object.keys(COLORS).join('|')})\\s+(\\S.*)$`)

export type EventLine = { word: string; color: string; rest: string }

// One line that opens with one of the first words, or null.
export const eventLine = (line: string): EventLine | null => {
  const [, word, rest] = FIRST.exec(line) ?? []
  return word && rest ? { word, color: COLORS[word as keyof typeof COLORS], rest } : null
}

export type Piece = { kind: 'text' | 'code' | 'name'; text: string }

// A `code` span, or a worker's short name with or without a decision number: `w174`, `w174.1`.
// A name inside a longer name or a path (`hub-w7`, `docs/w9.md`) is text.
const PIECE = /`([^`]+)`|(?<![\w./-])w[1-9]\d*(?:\.[1-9]\d*)?(?!\.?\w|[/-])/g

// A line as its words, each as the pieces it is drawn from. A code span is never split.
export const words = (line: string): Piece[][] =>
  (line.match(/(?:`[^`]+`|\S)+/g) ?? []).map(word => {
    const pieces: Piece[] = []
    let end = 0
    for (const found of word.matchAll(PIECE)) {
      if (found.index > end) pieces.push({ kind: 'text', text: word.slice(end, found.index) })
      pieces.push(found[1] ? { kind: 'code', text: found[1] } : { kind: 'name', text: found[0] })
      end = found.index + found[0].length
    }
    if (end < word.length) pieces.push({ kind: 'text', text: word.slice(end) })

    return pieces
  })
