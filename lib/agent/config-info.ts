// Client-safe config metadata. Model and tool wiring lives in configs.ts (server only).

export const CONFIG_IDS = ['A1', 'B1', 'A2', 'B2', 'A3', 'B3'] as const;
export type ConfigId = (typeof CONFIG_IDS)[number];

export interface ConfigInfo {
  label: string;
  provider: 'gemini' | 'ollama';
  modelKey: 'gemini' | 'qwen' | 'inkling';
  grounded: boolean;
}

export const CONFIGS: Record<ConfigId, ConfigInfo> = {
  A1: { label: 'Gemini 4 Neon, memory only', provider: 'gemini', modelKey: 'gemini', grounded: false },
  B1: { label: 'Gemini 4 Neon, tool-grounded', provider: 'gemini', modelKey: 'gemini', grounded: true },
  A2: { label: 'Qwen3 8B, memory only', provider: 'ollama', modelKey: 'qwen', grounded: false },
  B2: { label: 'Qwen3 8B, tool-grounded', provider: 'ollama', modelKey: 'qwen', grounded: true },
  A3: { label: 'Inkling 2 Mini, memory only', provider: 'ollama', modelKey: 'inkling', grounded: false },
  B3: { label: 'Inkling 2 Mini, tool-grounded', provider: 'ollama', modelKey: 'inkling', grounded: true },
};

export function isConfigId(value: unknown): value is ConfigId {
  return typeof value === 'string' && (CONFIG_IDS as readonly string[]).includes(value);
}
