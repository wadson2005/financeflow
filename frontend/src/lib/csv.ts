/** Minimal RFC 4180 CSV parser: comma-separated, double-quote quoting with
 * "" as an escaped quote, CRLF or LF line endings. No external dependency
 * for what is, in practice, a well-defined ~40-line algorithm. */
export function parseCsv(text: string): { headers: string[]; rows: string[][] } {
  const rows: string[][] = []
  let row: string[] = []
  let field = ''
  let inQuotes = false

  const pushField = () => {
    row.push(field)
    field = ''
  }
  const pushRow = () => {
    pushField()
    rows.push(row)
    row = []
  }

  for (let i = 0; i < text.length; i++) {
    const char = text[i]
    const next = text[i + 1]

    if (inQuotes) {
      if (char === '"' && next === '"') {
        field += '"'
        i++
      } else if (char === '"') {
        inQuotes = false
      } else {
        field += char
      }
      continue
    }

    if (char === '"') {
      inQuotes = true
    } else if (char === ',') {
      pushField()
    } else if (char === '\r') {
      // skip; \n (or end of text) handles the row break
    } else if (char === '\n') {
      pushRow()
    } else {
      field += char
    }
  }
  if (field.length > 0 || row.length > 0) {
    pushRow()
  }

  const nonEmptyRows = rows.filter((r) => !(r.length === 1 && r[0] === ''))
  const [headers, ...dataRows] = nonEmptyRows
  return { headers: headers ?? [], rows: dataRows }
}
