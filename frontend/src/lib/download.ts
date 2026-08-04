/** Authenticated downloads can't use a plain `<a href>` (no way to attach
 * the Authorization header), so the file is fetched as a blob and "clicked"
 * via a temporary object URL instead. */
export function downloadBlob(blob: Blob, filename: string) {
  const url = URL.createObjectURL(blob)
  const link = document.createElement('a')
  link.href = url
  link.download = filename
  link.click()
  URL.revokeObjectURL(url)
}
