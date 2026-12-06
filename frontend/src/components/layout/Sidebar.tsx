import {
  ArrowLeftRight,
  LayoutDashboard,
  Landmark,
  Settings,
  Tags,
  Wallet,
  Users,
} from 'lucide-react'
import { NavLink } from 'react-router-dom'
import { useIsAdmin } from '@/lib/permissions'
import { cn } from '@/lib/utils'

const navItems = [
  { to: '/', label: 'Dashboard', icon: LayoutDashboard, end: true, adminOnly: false },
  { to: '/transactions', label: 'Lançamentos', icon: ArrowLeftRight, adminOnly: false },
  { to: '/accounts', label: 'Contas bancárias', icon: Landmark, adminOnly: false },
  { to: '/categories', label: 'Categorias', icon: Tags, adminOnly: false },
  { to: '/cost-centers', label: 'Centros de custo', icon: Wallet, adminOnly: false },
  { to: '/users', label: 'Usuários', icon: Users, adminOnly: false },
  { to: '/settings', label: 'Configurações', icon: Settings, adminOnly: true },
]

/** The navigation links, shared by the desktop sidebar and the mobile drawer. */
export function SidebarNav({ onNavigate }: { onNavigate?: () => void }) {
  const isAdmin = useIsAdmin()

  return (
    <nav className="flex flex-col gap-1 p-2">
      {navItems
        .filter((item) => !item.adminOnly || isAdmin)
        .map(({ to, label, icon: Icon, end }) => (
          <NavLink
            key={to}
            to={to}
            end={end}
            onClick={onNavigate}
            className={({ isActive }) =>
              cn(
                'flex items-center gap-2 rounded-md px-3 py-2 text-sm font-medium transition-colors',
                isActive
                  ? 'bg-sidebar-accent text-sidebar-accent-foreground'
                  : 'text-sidebar-foreground/80 hover:bg-sidebar-accent hover:text-sidebar-accent-foreground',
              )
            }
          >
            <Icon className="size-4" />
            {label}
          </NavLink>
        ))}
    </nav>
  )
}

export function Sidebar() {
  return (
    <aside className="hidden w-60 shrink-0 border-r bg-sidebar text-sidebar-foreground md:block">
      <div className="flex h-14 items-center border-b px-4 font-semibold">FinanceFlow</div>
      <SidebarNav />
    </aside>
  )
}
