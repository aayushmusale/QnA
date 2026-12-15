import { describe, expect, it } from 'vitest'
import { GENERATION_STAGES, stageIndexAt } from './stages'

describe('stageIndexAt', () => {
  it('starts on the first stage', () => {
    expect(stageIndexAt(0)).toBe(0)
  })

  it('moves through stages as time passes', () => {
    expect(stageIndexAt(3_999)).toBe(0)
    expect(stageIndexAt(4_000)).toBe(1)
    expect(stageIndexAt(9_500)).toBe(2)
  })

  it('stays on the last stage however long it takes', () => {
    expect(stageIndexAt(10 * 60_000)).toBe(GENERATION_STAGES.length - 1)
  })

  it('has stage start times in increasing order', () => {
    const starts = GENERATION_STAGES.map((stage) => stage.startsAtMs)
    expect(starts).toEqual([...starts].sort((a, b) => a - b))
  })
})
