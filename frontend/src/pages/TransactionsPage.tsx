import {
  CheckCircle2,
  ChevronLeft,
  ChevronRight,
  Download,
  FileText,
  Pencil,
  Plus,
  Repeat,
  Trash2,
  Upload,
} from 'lucide-react'
import { useState } from 'react'
import { toast } from 'sonner'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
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
import { useCostCenters } from '@/features/cost-centers/hooks'
import { ImportCsvDialog } from '@/features/transactions/components/ImportCsvDialog'
import { TransactionFormDialog } from '@/features/transactions/components/TransactionFormDialog'
import {
  useDeleteTransaction,
  useExportExcel,
  useExportPdf,
  useMarkTransactionPaid,
  useTransactions,
} from '@/features/transactions/hooks'
import { transactionStatusLabels, transactionTypeLabels } from '@/features/transactions/schemas'
import { useFormatCurrency } from '@/features/settings/hooks'
import { getErrorMessage } from '@/lib/api-error'
import { getPeriodRange, periodPresetLabels, type PeriodPreset } from '@/lib/date-periods'
import { useCanWrite } from '@/lib/permissions'
import type { TransactionRead, TransactionStatus } from '@/types/api'

const PAGE_SIZE = 20
const NO_FILTER = '__all__'
type PeriodFilter = PeriodPreset | typeof NO_FILTER

export function TransactionsPage() {
  const canWrite = useCanWrite()
  const formatCurrency = useFormatCurrency()
  const { data: accounts } = useAccounts()
  const { data: categories } = useCategories()
  const { data: costCenters } = useCostCenters()
  const deleteTransaction = useDeleteTransaction()
  const markPaid = useMarkTransactionPaid()

  const [period, setPeriod] = useState<PeriodFilter>(NO_FILTER)
  const [bankAccountId, setBankAccountId] = useState(NO_FILTER)
  const [categoryId, setCategoryId] = useState(NO_FILTER)
  const [costCenterId, setCostCenterId] = useState(NO_FILTER)
  const [status, setStatus] = useState<TransactionStatus | typeof NO_FILTER>(NO_FILTER)
  const [search, setSearch] = useState('')
  const [offset, setOffset] = useState(0)

  const [dialogOpen, setDialogOpen] = useState(false)
  const [editingTransaction, setEditingTransaction] = useState<TransactionRead | null>(null)
  const [importDialogOpen, setImportDialogOpen] = useState(false)

  const dateRange = period !== NO_FILTER ? getPeriodRange(period) : null

  const filterParams = {
    date_from: dateRange?.dateFrom,
    date_to: dateRange?.dateTo,
    bank_account_id: bankAccountId !== NO_FILTER ? bankAccountId : undefined,
    category_id: categoryId !== NO_FILTER ? categoryId : undefined,
    cost_center_id: costCenterId !== NO_FILTER ? costCenterId : undefined,
    status: status !== NO_FILTER ? status : undefined,
    search: search || undefined,
  }

  const { data, isLoading } = useTransactions({ ...filterParams, limit: PAGE_SIZE, offset })
  const exportExcel = useExportExcel()
  const exportPdf = useExportPdf()

  const categoryById = new Map((categories ?? []).map((c) => [c.id, c]))
  const accountById = new Map((accounts ?? []).map((a) => [a.id, a]))
  const costCenterById = new Map((costCenters ?? []).map((c) => [c.id, c]))

  const resetFiltersAndPage =
    <T,>(setter: (value: T) => void) =>
    (value: T | null) => {
      if (value !== null) {
        setter(value)
      }
      setOffset(0)
    }

  const openCreateDialog = () => {
    setEditingTransaction(null)
    setDialogOpen(true)
  }

  const openEditDialog = (transaction: TransactionRead) => {
    setEditingTransaction(transaction)
    setDialogOpen(true)
  }

  const handleDelete = (transaction: TransactionRead) => {
    deleteTransaction.mutate(transaction.id, {
      onSuccess: () => toast.success('Lançamento excluído'),
      onError: (error) => toast.error(getErrorMessage(error)),
    })
  }

  const handleMarkPaid = (transaction: TransactionRead) => {
    markPaid.mutate(transaction.id, {
      onSuccess: () => toast.success('Lançamento marcado como pago'),
      onError: (error) => toast.error(getErrorMessage(error)),
    })
  }

  const total = data?.total ?? 0
  const hasNextPage = offset + PAGE_SIZE < total
  const hasPrevPage = offset > 0

  return (
    <div className="flex flex-col gap-4 p-4 sm:p-6">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <h1 className="text-xl font-semibold">Lançamentos</h1>
        <div className="flex flex-wrap gap-2">
          <Button
            variant="outline"
            disabled={exportExcel.isPending}
            onClick={() =>
              exportExcel.mutate(filterParams, {
                onError: (error) => toast.error(getErrorMessage(error)),
              })
            }
          >
            <Download className="size-4" />
            Excel
          </Button>
          <Button
            variant="outline"
            disabled={exportPdf.isPending}
            onClick={() =>
              exportPdf.mutate(filterParams, {
                onError: (error) => toast.error(getErrorMessage(error)),
              })
            }
          >
            <FileText className="size-4" />
            PDF
          </Button>
          {canWrite && (
            <>
              <Button variant="outline" onClick={() => setImportDialogOpen(true)}>
                <Upload className="size-4" />
                Importar CSV
              </Button>
              <Button onClick={openCreateDialog}>
                <Plus className="size-4" />
                Novo lançamento
              </Button>
            </>
          )}
        </div>
      </div>

      <div className="flex flex-wrap items-center gap-2">
        <Input
          placeholder="Buscar por descrição ou cliente/fornecedor..."
          value={search}
          onChange={(e) => resetFiltersAndPage(setSearch)(e.target.value)}
          className="w-full sm:w-64"
        />

        <Select value={period} onValueChange={resetFiltersAndPage(setPeriod)}>
          <SelectTrigger size="sm" className="w-40">
            <SelectValue />
          </SelectTrigger>
          <SelectContent>
            <SelectItem value={NO_FILTER}>Todo o período</SelectItem>
            {Object.entries(periodPresetLabels).map(([value, label]) => (
              <SelectItem key={value} value={value}>
                {label}
              </SelectItem>
            ))}
          </SelectContent>
        </Select>

        <Select value={bankAccountId} onValueChange={resetFiltersAndPage(setBankAccountId)}>
          <SelectTrigger size="sm" className="w-40">
            <SelectValue placeholder="Conta" />
          </SelectTrigger>
          <SelectContent>
            <SelectItem value={NO_FILTER}>Todas as contas</SelectItem>
            {(accounts ?? []).map((a) => (
              <SelectItem key={a.id} value={a.id}>
                {a.name}
              </SelectItem>
            ))}
          </SelectContent>
        </Select>

        <Select value={categoryId} onValueChange={resetFiltersAndPage(setCategoryId)}>
          <SelectTrigger size="sm" className="w-40">
            <SelectValue placeholder="Categoria" />
          </SelectTrigger>
          <SelectContent>
            <SelectItem value={NO_FILTER}>Todas as categorias</SelectItem>
            {(categories ?? []).map((c) => (
              <SelectItem key={c.id} value={c.id}>
                {c.name}
              </SelectItem>
            ))}
          </SelectContent>
        </Select>

        <Select value={costCenterId} onValueChange={resetFiltersAndPage(setCostCenterId)}>
          <SelectTrigger size="sm" className="w-44">
            <SelectValue placeholder="Centro de custo" />
          </SelectTrigger>
          <SelectContent>
            <SelectItem value={NO_FILTER}>Todos os centros de custo</SelectItem>
            {(costCenters ?? []).map((c) => (
              <SelectItem key={c.id} value={c.id}>
                {c.name}
              </SelectItem>
            ))}
          </SelectContent>
        </Select>

        <Select value={status} onValueChange={resetFiltersAndPage(setStatus)}>
          <SelectTrigger size="sm" className="w-36">
            <SelectValue placeholder="Status" />
          </SelectTrigger>
          <SelectContent>
            <SelectItem value={NO_FILTER}>Todos os status</SelectItem>
            {Object.entries(transactionStatusLabels).map(([value, label]) => (
              <SelectItem key={value} value={value}>
                {label}
              </SelectItem>
            ))}
          </SelectContent>
        </Select>
      </div>

      <div className="rounded-lg border">
        <Table>
          <TableHeader>
            <TableRow>
              <TableHead>Descrição</TableHead>
              <TableHead>Tipo</TableHead>
              <TableHead>Categoria</TableHead>
              <TableHead>Conta</TableHead>
              <TableHead>Centro de custo</TableHead>
              <TableHead>Vencimento</TableHead>
              <TableHead>Valor</TableHead>
              <TableHead>Status</TableHead>
              {canWrite && <TableHead className="w-32" />}
            </TableRow>
          </TableHeader>
          <TableBody>
            {isLoading && (
              <TableRow>
                <TableCell colSpan={9} className="text-center text-muted-foreground">
                  Carregando...
                </TableCell>
              </TableRow>
            )}
            {!isLoading && data?.items.length === 0 && (
              <TableRow>
                <TableCell colSpan={9} className="text-center text-muted-foreground">
                  Nenhum lançamento encontrado.
                </TableCell>
              </TableRow>
            )}
            {data?.items.map((transaction) => (
              <TableRow key={transaction.id}>
                <TableCell className="font-medium">
                  <span className="inline-flex items-center gap-1.5">
                    {transaction.description}
                    {transaction.recurrence && (
                      <Repeat
                        className="size-3.5 text-muted-foreground"
                        aria-label="Recorrente"
                      />
                    )}
                  </span>
                </TableCell>
                <TableCell>{transactionTypeLabels[transaction.type]}</TableCell>
                <TableCell>{categoryById.get(transaction.category_id)?.name ?? '—'}</TableCell>
                <TableCell>{accountById.get(transaction.bank_account_id)?.name ?? '—'}</TableCell>
                <TableCell>
                  {transaction.cost_center_id
                    ? (costCenterById.get(transaction.cost_center_id)?.name ?? '—')
                    : '—'}
                </TableCell>
                <TableCell>{transaction.due_date.split('-').reverse().join('/')}</TableCell>
                <TableCell
                  className={
                    transaction.type === 'income'
                      ? 'whitespace-nowrap text-emerald-600 tabular-nums'
                      : 'whitespace-nowrap text-destructive tabular-nums'
                  }
                >
                  {transaction.type === 'income' ? '+' : '-'}
                  {formatCurrency(transaction.amount)}
                </TableCell>
                <TableCell>
                  <Badge variant={transaction.status === 'paid' ? 'default' : 'secondary'}>
                    {transactionStatusLabels[transaction.status]}
                  </Badge>
                </TableCell>
                {canWrite && (
                  <TableCell className="flex justify-end gap-1">
                    {transaction.status === 'pending' && (
                      <Button
                        variant="ghost"
                        size="icon-sm"
                        aria-label="Marcar como pago"
                        title="Marcar como pago"
                        disabled={markPaid.isPending}
                        onClick={() => handleMarkPaid(transaction)}
                      >
                        <CheckCircle2 className="size-4" />
                      </Button>
                    )}
                    <Button
                      variant="ghost"
                      size="icon-sm"
                      aria-label="Editar"
                      onClick={() => openEditDialog(transaction)}
                    >
                      <Pencil className="size-4" />
                    </Button>
                    <Button
                      variant="ghost"
                      size="icon-sm"
                      aria-label="Excluir"
                      onClick={() => handleDelete(transaction)}
                    >
                      <Trash2 className="size-4" />
                    </Button>
                  </TableCell>
                )}
              </TableRow>
            ))}
          </TableBody>
        </Table>
      </div>

      <div className="flex items-center justify-between text-sm text-muted-foreground">
        <span>{total} lançamento(s)</span>
        <div className="flex items-center gap-2">
          <Button
            variant="outline"
            size="sm"
            disabled={!hasPrevPage}
            onClick={() => setOffset((o) => Math.max(0, o - PAGE_SIZE))}
          >
            <ChevronLeft className="size-4" />
            Anterior
          </Button>
          <Button
            variant="outline"
            size="sm"
            disabled={!hasNextPage}
            onClick={() => setOffset((o) => o + PAGE_SIZE)}
          >
            Próxima
            <ChevronRight className="size-4" />
          </Button>
        </div>
      </div>

      <TransactionFormDialog
        open={dialogOpen}
        onOpenChange={setDialogOpen}
        transaction={editingTransaction}
      />
      <ImportCsvDialog open={importDialogOpen} onOpenChange={setImportDialogOpen} />
    </div>
  )
}
