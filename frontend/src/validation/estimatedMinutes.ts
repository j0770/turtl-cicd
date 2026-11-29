import { number } from 'yup'

export const estimatedMinutesSchema = number()
  .transform((value, input) => (input === '' ? null : value))
  .nullable()
  .default(null)
  .typeError('Enter a positive whole number of minutes')
  .integer('Enter a whole number of minutes')
  .min(1, 'Enter at least 1 minute')
