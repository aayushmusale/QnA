export const STEPS = ['Upload', 'Quiz', 'Results'] as const
export type Step = (typeof STEPS)[number]
