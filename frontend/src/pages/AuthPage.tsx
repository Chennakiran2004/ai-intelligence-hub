import { FormEvent, useEffect, useState } from 'react'
import { Link, Navigate } from 'react-router-dom'
import { observer } from 'mobx-react-lite'
import { Picture } from '../components/Picture'
import { useStores } from '../stores/context'

export const AuthPage = observer(function AuthPage({ mode }: { mode: 'login' | 'register' }) {
  const { auth } = useStores()
  const [form, setForm] = useState({ username: '', email: '', password: '', password2: '' })
  const register = mode === 'register'
  useEffect(() => { auth.clearError() }, [auth, mode])
  if (auth.isAuthenticated) return <Navigate to="/app" replace />

  const submit = (event: FormEvent) => {
    event.preventDefault()
    if (register) void auth.register(form.username, form.email, form.password, form.password2)
    else void auth.login(form.username, form.password)
  }
  const field = (name: keyof typeof form, label: string, type: string, autoComplete: string) =>
    <label className="field">{label}<input className="input" type={type} autoComplete={autoComplete} value={form[name]} onChange={(e) => setForm({ ...form, [name]: e.target.value })} required /></label>

  return <div className="auth">
    <Picture className="auth-art" />
    <div className="auth-form">
      <div><h1>Intelligence Hub</h1><p className="muted">News in short. Answers in depth.</p></div>
      <form onSubmit={submit}>
        {field('username', 'Username', 'text', 'username')}
        {register && field('email', 'Email', 'email', 'email')}
        {field('password', 'Password', 'password', register ? 'new-password' : 'current-password')}
        {register && field('password2', 'Confirm password', 'password', 'new-password')}
        {auth.error && <p className="form-error" role="alert">{auth.error}</p>}
        <button className="button" disabled={auth.loading}>{auth.loading ? 'Please wait…' : register ? 'Create account' : 'Sign in'}</button>
      </form>
      <Link className="button secondary" to={register ? '/login' : '/register'}>{register ? 'I already have an account' : 'Create an account'}</Link>
    </div>
  </div>
})
