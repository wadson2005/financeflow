import { LogOut, Moon, Sun, UserRound } from 'lucide-react'
import { useTheme } from 'next-themes'
import { useNavigate } from 'react-router-dom'
import { Avatar, AvatarFallback, AvatarImage } from '@/components/ui/avatar'
import { Button } from '@/components/ui/button'
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuLabel,
  DropdownMenuSeparator,
  DropdownMenuTrigger,
} from '@/components/ui/dropdown-menu'
import { useLogout } from '@/features/auth/hooks'
import { useCompanySettings } from '@/features/settings/hooks'
import { initials } from '@/lib/initials'
import { roleLabels } from '@/lib/roles'
import { useSession } from '@/lib/use-session'
import { MobileNav } from './MobileNav'

export function Header() {
  const { user } = useSession()
  const { data: company } = useCompanySettings()
  const { theme, setTheme } = useTheme()
  const logout = useLogout()
  const navigate = useNavigate()

  const handleLogout = () => {
    logout.mutate(undefined, { onSuccess: () => navigate('/login', { replace: true }) })
  }

  return (
    <header className="flex h-14 items-center justify-between gap-2 border-b px-2 sm:px-4">
      <div className="flex min-w-0 items-center gap-1">
        <MobileNav />
        <span className="truncate text-sm font-medium text-muted-foreground">
          {company?.name}
        </span>
      </div>
      <div className="flex items-center gap-2">
        <Button
          variant="ghost"
          size="icon"
          className="relative"
          aria-label="Alternar tema"
          onClick={() => setTheme(theme === 'dark' ? 'light' : 'dark')}
        >
          <Sun className="size-4 scale-100 dark:scale-0" />
          <Moon className="absolute size-4 scale-0 dark:scale-100" />
        </Button>

        <DropdownMenu>
          <DropdownMenuTrigger
            render={<Button variant="ghost" className="flex items-center gap-2 px-2" />}
          >
            <Avatar className="size-7">
              {user?.avatar_url && <AvatarImage src={user.avatar_url} alt="" />}
              <AvatarFallback>{user ? initials(user.name) : '?'}</AvatarFallback>
            </Avatar>
            <span className="hidden text-sm font-medium sm:inline">{user?.name}</span>
          </DropdownMenuTrigger>
          <DropdownMenuContent align="end">
            <DropdownMenuLabel>
              <div className="flex flex-col">
                <span className="font-medium">{user?.name}</span>
                <span className="text-xs font-normal text-muted-foreground">
                  {user ? roleLabels[user.role] : ''}
                </span>
              </div>
            </DropdownMenuLabel>
            <DropdownMenuSeparator />
            <DropdownMenuItem onClick={() => navigate('/profile')}>
              <UserRound className="size-4" />
              Meu perfil
            </DropdownMenuItem>
            <DropdownMenuItem onClick={handleLogout} disabled={logout.isPending}>
              <LogOut className="size-4" />
              Sair
            </DropdownMenuItem>
          </DropdownMenuContent>
        </DropdownMenu>
      </div>
    </header>
  )
}
