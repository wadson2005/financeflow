import { AlertTriangle, CheckCheck, Clock, TrendingDown } from 'lucide-react'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { cn } from '@/lib/utils'
import type { AlertRead, AlertType } from '@/types/api'
import { useAlerts, useMarkAlertRead } from '../hooks'

const alertIcons: Record<AlertType, typeof Clock> = {
  due_soon: Clock,
  overdue: AlertTriangle,
  negative_cash_flow: TrendingDown,
  unusual_expense: AlertTriangle,
}

const criticalTypes: AlertType[] = ['overdue', 'negative_cash_flow']

function AlertRow({ alert }: { alert: AlertRead }) {
  const markRead = useMarkAlertRead()
  const Icon = alertIcons[alert.type]
  const isCritical = criticalTypes.includes(alert.type)

  return (
    <div
      className={cn(
        'flex items-start gap-2 rounded-md border p-2 text-sm',
        alert.is_read && 'opacity-50',
      )}
    >
      <Icon
        className={cn('mt-0.5 size-4 shrink-0', isCritical ? 'text-destructive' : 'text-muted-foreground')}
      />
      <p className="flex-1">{alert.message}</p>
      {!alert.is_read && (
        <Button
          variant="ghost"
          size="icon-sm"
          aria-label="Marcar como lido"
          onClick={() => markRead.mutate(alert.id)}
          disabled={markRead.isPending}
        >
          <CheckCheck className="size-4" />
        </Button>
      )}
    </div>
  )
}

export function AlertsPanel() {
  const { data: alerts, isLoading } = useAlerts()

  return (
    <Card>
      <CardHeader>
        <CardTitle className="text-base font-medium">Alertas</CardTitle>
      </CardHeader>
      <CardContent className="flex flex-col gap-2">
        {isLoading && <p className="text-sm text-muted-foreground">Carregando...</p>}
        {!isLoading && alerts?.length === 0 && (
          <p className="text-sm text-muted-foreground">Nenhum alerta no momento.</p>
        )}
        {alerts?.map((alert) => <AlertRow key={alert.id} alert={alert} />)}
      </CardContent>
    </Card>
  )
}
