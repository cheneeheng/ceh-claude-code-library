import type { On } from 'claude-code'

// Starts the opt-in bulk-read guards only while their threshold is set. A command hook in
// hooks.json has no condition on a variable, so it would start Python on every read and shell call.
// Called by fold-replies.tsx's register, since Claude Code takes one hooks module per plugin.
export function registerBulkReadGuards(on: On) {
  // No .catch: a guard that fails is skipped and the call runs, as the scripts themselves fail open.
  on('tool.call', { tool: ['Read', 'Bash', 'PowerShell'] }, async ($, e, next) => {
    // The scripts read the old name only while the new one is not set at all, even to a blank.
    const minLines =
      (await $.env.get('CEH_BULK_READER_MIN_LINES')) ?? (await $.env.get('BULK_READER_MIN_LINES'))
    if (!minLines?.trim()) return next(e)

    const script =
      e.tool === 'Read'
        ? `${$.plugin.root}/scripts/bulk-read-guard.py`
        : `${$.plugin.root}/scripts/bulk-read-bash-guard.py`
    // The scripts let the bulk-reader agent through, a subagent or a session started as it.
    const agentType = e.agentId
      ? (await $.agent.list()).find(agent => agent.id === e.agentId)?.type
      : (await $.session.info()).agentType
    const { stdout } = await $.process.run(['python3', '-I', '-S', script], {
      stdin: JSON.stringify({
        session_id: await $.session.id(),
        agent_type: agentType,
        tool_name: e.tool,
        tool_input: e,
      }),
      timeoutMs: 10_000,
    })
    if (!stdout.trim()) return next(e)

    return { deny: JSON.parse(stdout).hookSpecificOutput.permissionDecisionReason }
  })
}
