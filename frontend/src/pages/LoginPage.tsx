import { Link } from 'react-router-dom'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { LoginForm } from '@/features/auth/components/LoginForm'

export function LoginPage() {
  return (
    <div className="flex min-h-svh items-center justify-center p-6">
      <Card className="w-full max-w-sm">
        <CardHeader>
          <CardTitle className="text-xl">Entrar no FinanceFlow</CardTitle>
          <CardDescription>Gestão financeira simples para o seu negócio</CardDescription>
        </CardHeader>
        <CardContent className="flex flex-col gap-4">
          <LoginForm />
          <p className="text-center text-sm text-muted-foreground">
            Ainda não tem uma conta?{' '}
            <Link to="/signup" className="font-medium text-foreground underline">
              Cadastre sua empresa
            </Link>
          </p>
        </CardContent>
      </Card>
    </div>
  )
}
