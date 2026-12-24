import type { AgentInfo, On, SessionInfo } from 'claude-code'
import { expect, mock, test } from 'claude-code/testing'

const REASON = 'Blocked: big.txt is 400 lines'
const DENIAL = JSON.stringify({
  hookSpecificOutput: { hookEventName: 'PreToolUse', permissionDecision: 'deny', permissionDecisionReason: REASON },
})

// Stands for the session beneath the plugin: the tools run, and python3 answers `stdout`.
// Returns the programs started, each with what it read on stdin.
const session = (on: On, stdout: string) => {
  const started: { script: string; stdin: Record<string, unknown> }[] = []
  on('tool.call', () => ({ result: 'ran' }))
  on('session.id', () => ({ value: 's1' }))
  on('session.info', () => ({
    value: { transcriptPath: '', agentType: 'ceh-every-session:bulk-reader' } as SessionInfo,
  }))
  on('process.run',($, e) => {
    started.push({ script: e.argv.at(-1)!.split('/').at(-1)!, stdin: JSON.parse(e.init!.stdin!) })
    return { value: { exitCode: 0, stdout, stderr: '' } }
  })
  return started
}
const read = { tool: 'Read', file_path: 'big.txt' } as const

for (const [name, variables] of [
  ['unset', {}],
  ['blank', { CEH_BULK_READER_MIN_LINES: ' ' }],
  ['blank with the old name set', { CEH_BULK_READER_MIN_LINES: '', BULK_READER_MIN_LINES: '350' }],
] as const) {
  test(`with the threshold ${name}, a call starts no process`, async ($, on) => {
    mock.env(on, variables)
    const started = session(on, DENIAL)
    expect((await $.tool.call(read)).deny).toBeUndefined()
    await $.tool.call({ tool: 'Bash', command: 'cat big.txt' })
    expect(started).toEqual([])
  })
}

for (const name of ['CEH_BULK_READER_MIN_LINES', 'BULK_READER_MIN_LINES']) {
  test(`with ${name} set, a denial of the guard refuses the read`, async ($, on) => {
    mock.env(on, { [name]: '350' })
    const started = session(on, DENIAL)
    expect((await $.tool.call(read)).deny).toBe(REASON)
    expect(started).toHaveLength(1)
    expect(started[0]).toMatchObject({
      script: 'bulk-read-guard.py',
      stdin: { session_id: 's1', tool_name: 'Read', tool_input: { file_path: 'big.txt' } },
    })
  })
}

for (const tool of ['Bash', 'PowerShell'] as const) {
  test(`with the threshold set, a ${tool} call goes to the shell guard`, async ($, on) => {
    mock.env(on, { CEH_BULK_READER_MIN_LINES: '350' })
    const started = session(on, DENIAL)
    expect((await $.tool.call({ tool, command: 'cat big.txt' })).deny).toBe(REASON)
    expect(started[0]).toMatchObject({
      script: 'bulk-read-bash-guard.py',
      stdin: { tool_name: tool, tool_input: { command: 'cat big.txt' } },
    })
  })
}

test('a guard that prints nothing lets the call run', async ($, on) => {
  mock.env(on, { CEH_BULK_READER_MIN_LINES: '350' })
  const started = session(on, '')
  const ran = await $.tool.call(read)
  expect(ran.deny).toBeUndefined()
  expect(ran.result).toBe('ran')
  expect(started).toHaveLength(1)
})

test('a subagent is named to the guard by its own type', async ($, on) => {
  mock.env(on, { CEH_BULK_READER_MIN_LINES: '350' })
  const started = session(on, '')
  on('agent.list', () => ({
    value: [{ id: 'other', type: 'Explore' }, { id: 'a1', type: 'general-purpose' }] as AgentInfo[],
  }))
  await $.tool.call({ ...read, agentId: 'a1' })
  expect(started[0].stdin.agent_type).toBe('general-purpose')
})

test('a guard that cannot start lets the call run', async ($, on) => {
  mock.env(on, { CEH_BULK_READER_MIN_LINES: '350' })
  on('tool.call', () => ({ result: 'ran' }))
  on('process.run', () => ({ deny: 'python3 not found' }))
  expect((await $.tool.call(read)).result).toBe('ran')
})

test('a session started as an agent is named to the guard, which lets bulk-reader through', async ($, on) => {
  mock.env(on, { CEH_BULK_READER_MIN_LINES: '350' })
  const started = session(on, '')
  await $.tool.call(read)
  expect(started[0].stdin.agent_type).toBe('ceh-every-session:bulk-reader')
})
