import { FormEvent, useState } from 'react'
import { Link, Navigate, useNavigate } from 'react-router-dom'
import { observer } from 'mobx-react-lite'
import { Brand } from '../components/Brand'
import { useStores } from '../stores/context'

export const LoginPage = observer(function LoginPage() {
  const { auth } = useStores()
  const navigate = useNavigate()
  const [username, setUsername] = useState('')
  const [password, setPassword] = useState('')
  if (auth.isAuthenticated) return <Navigate to="/app" replace />
  const submit = async (event: FormEvent) => { event.preventDefault(); if (await auth.login(username, password)) navigate('/app') }
  return <div className="auth-page"><div className="auth-aside"><Brand /><div className="auth-aside-content"><div className="auth-kicker"><span /> YOUR PERSONAL INTELLIGENCE</div><h1>Make sense<br />of <em>what matters.</em></h1><p>A clearer view of the stories, ideas, and shifts shaping your world.</p><div className="auth-quote"><span>“</span><p>Less noise. More signal. A daily brief made for the questions you care about.</p><small>SIGNAL INTELLIGENCE</small></div><div className="auth-orbit orbit-one" /><div className="auth-orbit orbit-two" /></div><div className="auth-aside-foot">INDEPENDENT THINKING, AMPLIFIED <span>© 2026 SIGNAL</span></div></div>
    <div className="auth-main"><div className="auth-mobile-brand"><Brand /></div><div className="auth-form-wrap"><div className="auth-step">WELCOME BACK <span>01 / 02</span></div><h2>Sign in to your<br /><em>signal.</em></h2><p className="auth-subtitle">Your intelligence workspace is right where you left it.</p><form onSubmit={submit} className="auth-form"><label>USERNAME<span className="required">*</span><input autoComplete="username" value={username} onChange={(e) => setUsername(e.target.value)} placeholder="Your username" required /></label><label>PASSWORD<span className="required">*</span><input type="password" autoComplete="current-password" value={password} onChange={(e) => setPassword(e.target.value)} placeholder="Your password" required /></label>{auth.error && <div className="form-error">{auth.error}</div>}<button className="button button-dark button-full" disabled={auth.loading}>{auth.loading ? 'Signing in…' : 'Sign in'} <span>↗</span></button></form><div className="auth-switch">New to Signal? <Link to="/register">Create an account <span>↗</span></Link></div><div className="auth-privacy">By continuing, you agree to our <a href="#terms">Terms</a> and <a href="#privacy">Privacy Policy</a>.</div></div><div className="auth-bottom">© 2026 SIGNAL INTELLIGENCE <span>BUILT FOR A CURIOUS WORLD</span></div></div></div>
})
