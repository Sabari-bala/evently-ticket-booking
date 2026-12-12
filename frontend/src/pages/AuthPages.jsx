import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { ArrowLeft, Eye, EyeOff, Ticket } from 'lucide-react'
import toast from 'react-hot-toast'
import { useAuth } from '../context/useAuth'

function AuthShell({ title, subtitle, children, footer }) {
  return (
    <main className="flex min-h-screen items-center justify-center bg-slate-50 px-5 py-12">
      <div className="w-full max-w-md">
        <Link to="/" className="mb-8 flex items-center justify-center gap-2 text-xl font-bold text-slate-900">
          <span className="flex h-10 w-10 items-center justify-center rounded-xl bg-indigo-600 text-white"><Ticket size={21} /></span>
          evently<span className="text-indigo-600">.</span>
        </Link>
        <section className="rounded-3xl border border-slate-200 bg-white p-7 shadow-xl shadow-slate-200/50 sm:p-9">
          <Link to="/" className="mb-7 inline-flex items-center gap-2 text-sm font-medium text-slate-500 hover:text-indigo-600">
            <ArrowLeft size={16} /> Back to home
          </Link>
          <h1 className="text-2xl font-bold text-slate-950">{title}</h1>
          <p className="mt-2 text-sm leading-6 text-slate-500">{subtitle}</p>
          {children}
          <div className="mt-7 border-t border-slate-100 pt-6 text-center text-sm text-slate-500">{footer}</div>
        </section>
      </div>
    </main>
  )
}

function Field({ label, type = 'text', value, onChange, placeholder, autoComplete }) {
  const [visible, setVisible] = useState(false)
  const password = type === 'password'

  return (
    <label className="block">
      <span className="mb-2 block text-sm font-semibold text-slate-700">{label}</span>
      <span className="relative block">
        <input
          type={password && visible ? 'text' : type}
          value={value}
          onChange={event => onChange(event.target.value)}
          placeholder={placeholder}
          autoComplete={autoComplete}
          required
          className="w-full rounded-xl border border-slate-200 px-4 py-3 text-sm outline-none transition focus:border-indigo-500 focus:ring-4 focus:ring-indigo-100"
        />
        {password && (
          <button type="button" onClick={() => setVisible(!visible)} className="absolute right-3 top-1/2 -translate-y-1/2 text-slate-400">
            {visible ? <EyeOff size={18} /> : <Eye size={18} />}
          </button>
        )}
      </span>
    </label>
  )
}

function getError(error) {
  const data = error.response?.data
  if (!data) return 'Unable to connect. Check whether the backend server is running.'
  if (data.detail) return data.detail

  return Object.entries(data).flatMap(([field, value]) =>
    (Array.isArray(value) ? value : [value]).map(item => `${field}: ${item}`)
  ).join(' ') || 'Something went wrong.'
}

export function LoginPage() {
  const { login } = useAuth()
  const navigate = useNavigate()
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [submitting, setSubmitting] = useState(false)

  async function handleSubmit(event) {
    event.preventDefault()
    setSubmitting(true)
    try {
      const data = await login(email.trim().toLowerCase(), password)
      toast.success('Welcome back!')
      navigate(data.role === 'ADMIN' ? '/admin' : '/dashboard', { replace: true })
    } catch (error) {
      toast.error(getError(error))
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <AuthShell title="Welcome back" subtitle="Sign in to discover events and manage your bookings."
      footer={<>Don't have an account? <Link to="/register" className="font-semibold text-indigo-600">Create account</Link></>}>
      <form onSubmit={handleSubmit} className="mt-7 space-y-5">
        <Field label="Email address" type="email" value={email} onChange={setEmail} placeholder="you@example.com" autoComplete="email" />
        <Field label="Password" type="password" value={password} onChange={setPassword} placeholder="Enter your password" autoComplete="current-password" />
        <button disabled={submitting} className="w-full rounded-xl bg-indigo-600 px-5 py-3.5 text-sm font-semibold text-white transition hover:bg-indigo-700 disabled:opacity-60">
          {submitting ? 'Signing in...' : 'Sign in'}
        </button>
      </form>
    </AuthShell>
  )
}

export function RegisterPage() {
  const { register } = useAuth()
  const navigate = useNavigate()
  const [name, setName] = useState('')
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [submitting, setSubmitting] = useState(false)

  async function handleSubmit(event) {
    event.preventDefault()
    setSubmitting(true)
    try {
      const data = await register(name.trim(), email.trim().toLowerCase(), password)
      toast.success('Your account has been created!')
      navigate(data.role === 'ADMIN' ? '/admin' : '/dashboard', { replace: true })
    } catch (error) {
      toast.error(getError(error))
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <AuthShell title="Create your account" subtitle="Join Evently and start planning your next experience."
      footer={<>Already have an account? <Link to="/login" className="font-semibold text-indigo-600">Sign in</Link></>}>
      <form onSubmit={handleSubmit} className="mt-7 space-y-5">
        <Field label="Full name" value={name} onChange={setName} placeholder="Your name" autoComplete="name" />
        <Field label="Email address" type="email" value={email} onChange={setEmail} placeholder="you@example.com" autoComplete="email" />
        <Field label="Password" type="password" value={password} onChange={setPassword} placeholder="Create a strong password" autoComplete="new-password" />
        <p className="text-xs leading-5 text-slate-500">Your password must meet the server's password security requirements.</p>
        <button disabled={submitting} className="w-full rounded-xl bg-indigo-600 px-5 py-3.5 text-sm font-semibold text-white transition hover:bg-indigo-700 disabled:opacity-60">
          {submitting ? 'Creating account...' : 'Create account'}
        </button>
      </form>
    </AuthShell>
  )
}