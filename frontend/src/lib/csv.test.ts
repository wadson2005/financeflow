import { describe, expect, it } from 'vitest'
import { parseCsv } from './csv'

describe('parseCsv', () => {
  it('parses headers and simple rows', () => {
    const { headers, rows } = parseCsv('a,b,c\n1,2,3\n4,5,6')
    expect(headers).toEqual(['a', 'b', 'c'])
    expect(rows).toEqual([
      ['1', '2', '3'],
      ['4', '5', '6'],
    ])
  })

  it('handles CRLF line endings', () => {
    const { headers, rows } = parseCsv('a,b\r\n1,2\r\n3,4')
    expect(headers).toEqual(['a', 'b'])
    expect(rows).toEqual([
      ['1', '2'],
      ['3', '4'],
    ])
  })

  it('handles quoted fields containing commas', () => {
    const { rows } = parseCsv('a,b\n"Rio de Janeiro, RJ",100')
    expect(rows).toEqual([['Rio de Janeiro, RJ', '100']])
  })

  it('handles escaped double quotes inside quoted fields', () => {
    const { rows } = parseCsv('a\n"She said ""hi"""')
    expect(rows).toEqual([['She said "hi"']])
  })

  it('ignores trailing blank lines', () => {
    const { rows } = parseCsv('a,b\n1,2\n\n')
    expect(rows).toEqual([['1', '2']])
  })

  it('returns empty headers and rows for empty input', () => {
    const { headers, rows } = parseCsv('')
    expect(headers).toEqual([])
    expect(rows).toEqual([])
  })
})
