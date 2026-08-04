import { useState } from 'react'
import { toast } from 'sonner'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import {
  Dialog,
  DialogContent,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from '@/components/ui/dialog'
import { Label } from '@/components/ui/label'
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '@/components/ui/select'
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from '@/components/ui/table'
import { useAccounts } from '@/features/accounts/hooks'
import { useCategories } from '@/features/categories/hooks'
import { getErrorMessage } from '@/lib/api-error'
import { parseCsv } from '@/lib/csv'
import type { TransactionPayload } from '../api'
import { useImportTransactions } from '../hooks'
import {
  downloadCsvTemplate,
  fieldLabels,
  NO_COLUMN,
  OPTIONAL_FIELDS,
  REQUIRED_FIELDS,
  resolveRow,
  type FieldMapping,
  type MappableField,
} from '../import-utils'

type Step = 'upload' | 'mapping' | 'preview'

type ImportCsvDialogProps = {
  open: boolean
  onOpenChange: (open: boolean) => void
}

const ALL_FIELDS: MappableField[] = [...REQUIRED_FIELDS, ...OPTIONAL_FIELDS]
const REQUIRED_SET: readonly string[] = REQUIRED_FIELDS

export function ImportCsvDialog({ open, onOpenChange }: ImportCsvDialogProps) {
  const { data: accounts } = useAccounts()
  const { data: categories } = useCategories()
  const importTransactions = useImportTransactions()

  const [step, setStep] = useState<Step>('upload')
  const [headers, setHeaders] = useState<string[]>([])
  const [rows, setRows] = useState<string[][]>([])
  const [bankAccountId, setBankAccountId] = useState('')
  const [mapping, setMapping] = useState<FieldMapping>({})

  const resetState = () => {
    setStep('upload')
    setHeaders([])
    setRows([])
    setBankAccountId('')
    setMapping({})
  }

  const handleOpenChange = (nextOpen: boolean) => {
    if (!nextOpen) resetState()
    onOpenChange(nextOpen)
  }

  const handleFileSelected = async (file: File) => {
    const text = await file.text()
    const parsed = parseCsv(text)
    if (parsed.headers.length === 0) {
      toast.error('Não foi possível ler o arquivo CSV')
      return
    }
    setHeaders(parsed.headers)
    setRows(parsed.rows)

    const autoMapping: FieldMapping = {}
    for (const field of ALL_FIELDS) {
      const match = parsed.headers.find((h) => h.trim().toLowerCase() === field.replace('_', ''))
      if (match) autoMapping[field] = match
    }
    setMapping(autoMapping)
    setStep('mapping')
  }

  const resolvedRows = categories
    ? rows.map((row) => resolveRow(row, headers, mapping, categories, bankAccountId))
    : []
  const validCount = resolvedRows.filter((r) => r.ok).length

  const canProceedToPreview =
    bankAccountId !== '' &&
    REQUIRED_FIELDS.every((field) => {
      const header = mapping[field]
      return header && header !== NO_COLUMN
    })

  const handleConfirmImport = () => {
    const payloads: TransactionPayload[] = []
    for (const result of resolvedRows) {
      if (result.ok) payloads.push(result.payload)
    }

    importTransactions.mutate(payloads, {
      onSuccess: (result) => {
        if (result.errors.length > 0) {
          toast.warning(
            `${result.created} lançamento(s) importado(s), ${result.errors.length} com erro`,
          )
        } else {
          toast.success(`${result.created} lançamento(s) importado(s)`)
        }
        handleOpenChange(false)
      },
      onError: (error) => toast.error(getErrorMessage(error)),
    })
  }

  return (
    <Dialog open={open} onOpenChange={handleOpenChange}>
      <DialogContent className="max-h-[90vh] overflow-y-auto sm:max-w-2xl">
        <DialogHeader>
          <DialogTitle>Importar lançamentos via CSV</DialogTitle>
        </DialogHeader>

        {step === 'upload' && (
          <div className="flex flex-col gap-4">
            <p className="text-sm text-muted-foreground">
              Envie um arquivo CSV com seus lançamentos. Baixe o modelo abaixo para ver o formato
              esperado — categorias precisam já existir e são casadas pelo nome.
            </p>
            <Button variant="outline" onClick={downloadCsvTemplate} className="self-start">
              Baixar modelo CSV
            </Button>
            <input
              type="file"
              accept=".csv,text/csv"
              onChange={(e) => {
                const file = e.target.files?.[0]
                if (file) handleFileSelected(file)
              }}
            />
          </div>
        )}

        {step === 'mapping' && (
          <div className="flex flex-col gap-4">
            <div className="flex flex-col gap-2">
              <Label>Conta bancária (aplicada a todos os lançamentos)</Label>
              <Select value={bankAccountId} onValueChange={(v) => v && setBankAccountId(v)}>
                <SelectTrigger className="w-full">
                  <SelectValue placeholder="Selecione" />
                </SelectTrigger>
                <SelectContent>
                  {(accounts ?? []).map((a) => (
                    <SelectItem key={a.id} value={a.id}>
                      {a.name}
                    </SelectItem>
                  ))}
                </SelectContent>
              </Select>
            </div>

            <div className="grid grid-cols-2 gap-4">
              {ALL_FIELDS.map((field) => (
                <div key={field} className="flex flex-col gap-2">
                  <Label>
                    {fieldLabels[field]}
                    {REQUIRED_SET.includes(field) && <span className="text-destructive"> *</span>}
                  </Label>
                  <Select
                    value={mapping[field] ?? NO_COLUMN}
                    onValueChange={(value) =>
                      value && setMapping((m) => ({ ...m, [field]: value }))
                    }
                  >
                    <SelectTrigger className="w-full">
                      <SelectValue />
                    </SelectTrigger>
                    <SelectContent>
                      <SelectItem value={NO_COLUMN}>Nenhuma coluna</SelectItem>
                      {headers.map((h) => (
                        <SelectItem key={h} value={h}>
                          {h}
                        </SelectItem>
                      ))}
                    </SelectContent>
                  </Select>
                </div>
              ))}
            </div>

            <DialogFooter>
              <Button variant="outline" onClick={() => setStep('upload')}>
                Voltar
              </Button>
              <Button disabled={!canProceedToPreview} onClick={() => setStep('preview')}>
                Continuar
              </Button>
            </DialogFooter>
          </div>
        )}

        {step === 'preview' && (
          <div className="flex flex-col gap-4">
            <p className="text-sm text-muted-foreground">
              {validCount} de {rows.length} linha(s) prontas para importar.
            </p>
            <div className="max-h-80 overflow-y-auto rounded-lg border">
              <Table>
                <TableHeader>
                  <TableRow>
                    <TableHead>Linha</TableHead>
                    <TableHead>Descrição</TableHead>
                    <TableHead>Valor</TableHead>
                    <TableHead>Vencimento</TableHead>
                    <TableHead>Status</TableHead>
                  </TableRow>
                </TableHeader>
                <TableBody>
                  {resolvedRows.map((result, index) => (
                    <TableRow key={index}>
                      <TableCell>{index + 2}</TableCell>
                      {result.ok ? (
                        <>
                          <TableCell>{result.payload.description}</TableCell>
                          <TableCell>{result.payload.amount}</TableCell>
                          <TableCell>{result.payload.due_date}</TableCell>
                          <TableCell>
                            <Badge>OK</Badge>
                          </TableCell>
                        </>
                      ) : (
                        <TableCell colSpan={4} className="text-destructive">
                          {result.error}
                        </TableCell>
                      )}
                    </TableRow>
                  ))}
                </TableBody>
              </Table>
            </div>

            <DialogFooter>
              <Button variant="outline" onClick={() => setStep('mapping')}>
                Voltar
              </Button>
              <Button
                disabled={validCount === 0 || importTransactions.isPending}
                onClick={handleConfirmImport}
              >
                {importTransactions.isPending
                  ? 'Importando...'
                  : `Importar ${validCount} lançamento(s)`}
              </Button>
            </DialogFooter>
          </div>
        )}
      </DialogContent>
    </Dialog>
  )
}
