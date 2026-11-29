import { describe, expect, it } from 'vitest'
import { estimatedMinutesSchema } from './estimatedMinutes'

describe('estimatedMinutesSchema', () => {
  it('converts the form input to minutes and saves a cleared field as null', async () => {
    expect(estimatedMinutesSchema.cast('20')).toBe(20)
    expect(estimatedMinutesSchema.cast('')).toBeNull()
    await expect(estimatedMinutesSchema.validate('20')).resolves.toBe(20)
    await expect(estimatedMinutesSchema.validate('')).resolves.toBeNull()
    await expect(estimatedMinutesSchema.validate(null)).resolves.toBeNull()
  })

  it.each([0, -1, 1.5])('rejects %s as a time estimate', async (value) => {
    await expect(estimatedMinutesSchema.validate(value)).rejects.toThrow()
  })
})
