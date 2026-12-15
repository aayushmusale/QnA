/** Letters shown beside answer options, in display order. */
export const OPTION_LABELS = ['A', 'B', 'C', 'D'] as const

export function optionLabel(index: number): string {
  return OPTION_LABELS[index] ?? String(index + 1)
}
