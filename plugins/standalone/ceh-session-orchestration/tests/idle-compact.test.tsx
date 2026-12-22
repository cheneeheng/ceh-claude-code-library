import type { On } from 'claude-code'
import { expect, mock, test } from 'claude-code/testing'

const MINUTE = 60_000
const worker = { CEH_ORCHESTRATION_WORKER: 'repo' }

// Stands for the engine beneath the mod: the settings hooks at SessionStart, the context size,
// compaction, and the lines $.ui.log writes, by where they go.
const world = (on: On, tokens: number | undefined, compact: 'ok' | 'veto' | 'reject' = 'ok') => {
  const compactions: unknown[] = []
  const lines = { transcript: [] as string[], debug: [] as string[] }
  on('classic.SessionStart', () => ({}))
  on('turn.start', (_$, e) => ({ turnId: e.turnId }))
  on('turn.complete', (_$, e) => ({
    text: e.answer,
    usage: { model: 'm', input_tokens: 5, output_tokens: 1, cache_read_input_tokens: 2000, cache_creation_input_tokens: 100 },
  }))
  on('session.usage', () => ({ value: { startedAt: 0, context: { tokens, window: 1_000_000 }, rateLimits: [] } }))
  on('session.compact', (_$, e) => {
    if (compact === 'reject') throw new Error('rejected')
    if (compact === 'veto') return { skip: 'blocked by a PreCompact hook' }
    compactions.push(e)
    return { messages: [{ role: 'user', text: 'summary', toolUses: [] }], tokensBefore: tokens, tokensAfter: 6000 }
  })
  on('ui.log', (_$, e) => {
    lines[e.to].push(e.text)
    return { value: undefined }
  })

  return { compactions, lines }
}

const startup = { source: 'startup' as const, session_id: 's1' }
const turn = { turnId: 't1', answer: 'hi', durationMs: 5, isAborted: false, reason: 'answer' } as const
// A compaction the mod did not start: Claude Code's own, or the person's /compact.
const foreign = { trigger: 'auto' as const, messages: [{ role: 'user' as const, text: 'hi', toolUses: [] }] }

test('a worker idle 55 minutes at 200,000 tokens is compacted and the notice printed', async ($, on) => {
  mock.env(on, worker)
  const clock = mock.clock(on)
  const w = world(on, 200_000)
  await $.classic.SessionStart(startup)
  await $.turn.complete(turn)
  await clock.advance(55 * MINUTE - 1)
  expect(w.compactions.length).toBe(0)
  await clock.advance(1)
  expect(w.compactions.length).toBe(1)
  expect(w.lines.transcript).toEqual(['idle compaction after 55 idle minutes: 200000 -> 6000 tokens'])
})

test('one token below the size minimum the timer compacts nothing and writes only a debug line', async ($, on) => {
  mock.env(on, worker)
  const clock = mock.clock(on)
  const w = world(on, 199_999)
  await $.classic.SessionStart(startup)
  await $.turn.complete(turn)
  await clock.advance(55 * MINUTE)
  expect(w.compactions.length).toBe(0)
  expect(w.lines.transcript).toEqual([])
  expect(w.lines.debug.length).toBe(1)
})

// The size is unknown until a response after a compaction, so the last turn's own input size
// (2105 here, from the stand-in's usage) must not stand in for it.
test('with no size from the session, nothing is compacted', async ($, on) => {
  mock.env(on, { ...worker, CEH_ORCHESTRATION_IDLE_COMPACT_MIN_TOKENS: '2105' })
  const clock = mock.clock(on)
  const w = world(on, undefined)
  await $.classic.SessionStart(startup)
  await $.turn.complete(turn)
  await clock.advance(55 * MINUTE)
  expect(w.compactions.length).toBe(0)
  expect(w.lines.debug).toEqual(['idle compaction skipped: unknown tokens, below 2105'])
})

test('a compaction from elsewhere cancels the timer, even while the size still reads as before', async ($, on) => {
  mock.env(on, worker)
  const clock = mock.clock(on)
  const w = world(on, 250_000)
  await $.classic.SessionStart(startup)
  await $.turn.complete(turn)
  await clock.advance(54 * MINUTE)
  await $.session.compact(foreign)
  await clock.advance(55 * MINUTE)
  expect(w.compactions.length).toBe(1)
  expect(w.lines.transcript).toEqual([])
})

test("a subagent's compaction and a precompute leave the timer running", async ($, on) => {
  mock.env(on, worker)
  const clock = mock.clock(on)
  const w = world(on, 250_000)
  await $.classic.SessionStart(startup)
  await $.turn.complete(turn)
  await $.session.compact({ ...foreign, agentId: 'agent-1' })
  await $.session.compact({ ...foreign, trigger: 'precompute' })
  await clock.advance(55 * MINUTE)
  // Two from elsewhere, then the timer's own.
  expect(w.compactions.length).toBe(3)
})

test('a vetoed compaction from elsewhere leaves the timer running', async ($, on) => {
  mock.env(on, worker)
  const clock = mock.clock(on)
  const w = world(on, 250_000, 'veto')
  await $.classic.SessionStart(startup)
  await $.turn.complete(turn)
  await $.session.compact(foreign)
  await clock.advance(55 * MINUTE)
  // Only the timer's own attempt writes a line.
  expect(w.lines.debug).toEqual(['idle compaction vetoed: blocked by a PreCompact hook'])
})

test('a session with no orchestration role is never compacted', async ($, on) => {
  mock.env(on, { TEMP: '/tmp' })
  const clock = mock.clock(on)
  const w = world(on, 250_000)
  await $.classic.SessionStart(startup)
  await $.turn.complete(turn)
  await clock.advance(55 * MINUTE)
  expect(w.compactions.length).toBe(0)
})

test('the orchestrator, named by a lock the loader wrote, is compacted too', async ($, on) => {
  mock.env(on, { TEMP: '/tmp' })
  on('fs.list', () => ({ value: [{ name: 'abc.json', kind: 'file' as const, size: 1, mtimeMs: 0, isLink: false }] }))
  on('fs.read', () => ({ value: JSON.stringify({ sessionId: 's1' }) }))
  const clock = mock.clock(on)
  const w = world(on, 250_000)
  await $.classic.SessionStart(startup)
  await $.turn.complete(turn)
  await clock.advance(55 * MINUTE)
  expect(w.compactions.length).toBe(1)
})

test('a turn starting before the timer fires cancels it', async ($, on) => {
  mock.env(on, worker)
  const clock = mock.clock(on)
  const w = world(on, 250_000)
  await $.classic.SessionStart(startup)
  await $.turn.complete(turn)
  await clock.advance(30 * MINUTE)
  await $.turn.start({ turnId: 't2', text: 'next' })
  await clock.advance(55 * MINUTE)
  expect(w.compactions.length).toBe(0)
})

test('a subagent turn neither starts nor cancels the timer', async ($, on) => {
  mock.env(on, worker)
  const clock = mock.clock(on)
  const w = world(on, 250_000)
  await $.classic.SessionStart(startup)
  await $.turn.complete(turn)
  await $.turn.start({ turnId: 'a1', text: 'sub', agentId: 'agent-1' })
  await $.turn.complete({ ...turn, turnId: 'a1', agentId: 'agent-1' })
  await clock.advance(55 * MINUTE)
  expect(w.compactions.length).toBe(1)
})

test('a vetoed compaction writes only a debug line', async ($, on) => {
  mock.env(on, worker)
  const clock = mock.clock(on)
  const w = world(on, 250_000, 'veto')
  await $.classic.SessionStart(startup)
  await $.turn.complete(turn)
  await clock.advance(55 * MINUTE)
  expect(w.lines.transcript).toEqual([])
  expect(w.lines.debug).toEqual(['idle compaction vetoed: blocked by a PreCompact hook'])
})

test('a rejected compaction prints the failure', async ($, on) => {
  mock.env(on, worker)
  const clock = mock.clock(on)
  const w = world(on, 250_000, 'reject')
  await $.classic.SessionStart(startup)
  await $.turn.complete(turn)
  await clock.advance(55 * MINUTE)
  // The test engine turns the stand-in's throw into a rejection with a reason of its own, so only
  // the line's start is the mod's.
  expect(w.lines.transcript.length).toBe(1)
  expect(w.lines.transcript[0]).toMatch(/^idle compaction failed: \S/)
  expect(w.lines.debug).toEqual([])
})

test('both settings come from their environment variables', async ($, on) => {
  mock.env(on, { ...worker, CEH_ORCHESTRATION_IDLE_COMPACT_MINUTES: '1.5', CEH_ORCHESTRATION_IDLE_COMPACT_MIN_TOKENS: '1000' })
  const clock = mock.clock(on)
  const w = world(on, 1000)
  await $.classic.SessionStart(startup)
  await $.turn.complete(turn)
  await clock.advance(1.5 * MINUTE)
  expect(w.compactions.length).toBe(1)
  expect(w.lines.transcript).toEqual(['idle compaction after 1.5 idle minutes: 1000 -> 6000 tokens'])
})

test('invalid values give the defaults', async ($, on) => {
  mock.env(on, { ...worker, CEH_ORCHESTRATION_IDLE_COMPACT_MINUTES: '0', CEH_ORCHESTRATION_IDLE_COMPACT_MIN_TOKENS: '1.5' })
  const clock = mock.clock(on)
  const w = world(on, 199_999)
  await $.classic.SessionStart(startup)
  await $.turn.complete(turn)
  // A 0-minute timer would have fired at once: the default 55 held.
  await clock.advance(54 * MINUTE)
  expect(w.lines.debug).toEqual([])
  await clock.advance(MINUTE)
  // 1.5 tokens would have compacted 199,999: the default 200,000 held.
  expect(w.compactions.length).toBe(0)
  expect(w.lines.debug.length).toBe(1)
})

test('idle-compact in CEH_DISABLED_HOOKS turns the mod off', async ($, on) => {
  mock.env(on, { ...worker, CEH_DISABLED_HOOKS: 'load-orchestrator, idle-compact' })
  const clock = mock.clock(on)
  const w = world(on, 250_000)
  await $.classic.SessionStart(startup)
  await $.turn.complete(turn)
  await clock.advance(55 * MINUTE)
  expect(w.compactions.length).toBe(0)
  expect(w.lines.debug).toEqual([])
})
