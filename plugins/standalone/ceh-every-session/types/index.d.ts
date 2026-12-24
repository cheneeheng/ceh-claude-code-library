/** A fold toggled by hand away from the mode's default: a section, `<requestId>#<index>`, or a card's lines, `<requestId>#d<index>`. */
export type SectionId = string

declare module 'claude-code' {
  interface PluginState {
    'ceh-every-session': {
      open: SectionId[]
      /** The option index picked per decision, keyed `<requestId>#d<index>`. */
      picked: Record<string, number>
      /** True when /details on opens every topic. */
      showAll: boolean
    }
  }
}
