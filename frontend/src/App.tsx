import { QueryClientProvider } from '@tanstack/react-query'
import { ThemeProvider } from 'next-themes'
import { useEffect } from 'react'
import { RouterProvider } from 'react-router-dom'
import { Toaster } from '@/components/ui/sonner'
import { bootstrapSession } from '@/lib/api-client'
import { queryClient } from '@/lib/query-client'
import { useSession } from '@/lib/use-session'
import { router } from '@/routes'

function AppRouter() {
  const { isBootstrapping } = useSession()

  useEffect(() => {
    bootstrapSession()
  }, [])

  if (isBootstrapping) {
    return <div className="flex min-h-svh items-center justify-center text-muted-foreground" />
  }

  return <RouterProvider router={router} />
}

function App() {
  return (
    <ThemeProvider attribute="class" defaultTheme="system" enableSystem>
      <QueryClientProvider client={queryClient}>
        <AppRouter />
        <Toaster />
      </QueryClientProvider>
    </ThemeProvider>
  )
}

export default App
