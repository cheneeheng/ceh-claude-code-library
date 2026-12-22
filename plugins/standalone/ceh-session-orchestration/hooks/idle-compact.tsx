import { atom, read } from 'claude-code'
import type { EngineInterface, On, Timer } from 'claude-code'

import type { Role } from '../types'

// The role role-label.tsx sets at session start, read through the same reference.
const role = atom({ plugin: 'ceh-session-orchestration', key: 'role' } as const, '' as Role)

// Compacts an orchestrator or worker session that sat idle long enough for its one-hour prompt
// cache to be near expiry, so the next request reads a summary instead of rewriting the whole
// conversation to the cache. Module state starts over at a reload, which drops a pending timer:
// the next turn end starts a new one.
let timer: Timer | undefined

// An environment value as a number, or the fallback when it is unset or not what isValid accepts.
// The caller reads it, since $.env.get takes only a literal name.
function setting(raw: string | undefined, fallback: number, isValid: (n: number) => boolean) {
  const value = Number(raw)
  return raw && isValid(value) ? value : fallback
}

async function fire($: EngineInterface, minutes: number, minTokens: number) {
  timer = undefined
  if (!(await read($, role))) return
  // No fallback to an earlier turn's size: the session has none right after a compaction, when the
  // old size is the wrong one.
  const tokens = (await $.session.usage()).context.tokens
  if (tokens === undefined || tokens < minTokens) {
    $.ui.log(`idle compaction skipped: ${tokens ?? 'unknown'} tokens, below ${minTokens}`, { to: 'debug' })
    return
  }
  try {
    const result = await $.session.compact()
    if (result.skip !== undefined) {
      $.ui.log(`idle compaction vetoed: ${result.skip}`, { to: 'debug' })
      return
    }
    $.ui.log(`idle compaction after ${minutes} idle minutes: ${result.tokensBefore} -> ${result.tokensAfter} tokens`)
  } catch (error) {
    $.ui.log(`idle compaction failed: ${error instanceof Error ? error.message : String(error)}`)
  }
}

// Called by role-label.tsx's register, since Claude Code takes one hooks module per plugin.
export function registerIdleCompact(on: On) {
  on('turn.start', async ($, e, next) => {
    if (e.agentId === undefined) {
      timer?.cancel()
      timer = undefined
    }
    return next(e)
  })

  on('turn.complete', async ($, e, next) => {
    const result = await next(e)
    if (e.agentId !== undefined) return result
    const disabled = ((await $.env.get('CEH_DISABLED_HOOKS')) ?? '').replace(/ /g, '').split(',')
    if (disabled.includes('idle-compact')) return result
    const minutes = setting(await $.env.get('CEH_ORCHESTRATION_IDLE_COMPACT_MINUTES'), 55, n => n > 0)
    const minTokens = setting(
      await $.env.get('CEH_ORCHESTRATION_IDLE_COMPACT_MIN_TOKENS'),
      200_000,
      n => Number.isInteger(n) && n >= 1,
    )
    timer?.cancel()
    timer = $.clock.after(minutes * 60_000, () => void fire($, minutes, minTokens))
    return result
  })

  // A compaction from anywhere, such as Claude Code's own idle one or /compact, runs no turn, so
  // only this cancels the timer. The next turn end starts a new one. A precompute installs
  // nothing, and a skip leaves the conversation as it was.
  on('session.compact', async ($, e, next) => {
    const result = await next(e)
    if (e.agentId === undefined && e.trigger !== 'precompute' && result.skip === undefined) {
      timer?.cancel()
      timer = undefined
    }
    return result
  })
}
