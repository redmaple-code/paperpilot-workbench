/* Compatibility entry; the persistent chat implementation loads immediately before this. */
const agentWorkspace = window.paperpilot;
if (!agentWorkspace?.standaloneModule || agentWorkspace.standaloneOutline || agentWorkspace.standaloneModuleId === 'agent') {
  agentWorkspace?.startAgentConversationUI?.();
}
