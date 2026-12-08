import { describe, expect, it } from 'vitest'
import { toChartRows } from './chart-rows'

const item = (name: string, total: string) => ({ category_id: name, name, total })

describe('toChartRows', () => {
  it('keeps every category when under the limit', () => {
    expect(toChartRows([item('A', '10.00'), item('B', '5.50')], 3)).toEqual([
      { name: 'A', total: 10 },
      { name: 'B', total: 5.5 },
    ])
  })

  it('folds the tail into "Outras"', () => {
    const rows = toChartRows(
      [item('A', '50'), item('B', '30'), item('C', '10'), item('D', '5')],
      3,
    )
    expect(rows).toEqual([
      { name: 'A', total: 50 },
      { name: 'B', total: 30 },
      { name: 'Outras', total: 15 },
    ])
  })
})
