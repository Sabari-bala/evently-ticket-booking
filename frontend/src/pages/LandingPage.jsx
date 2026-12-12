import { useState } from 'react'
import { ArrowRight, CalendarDays, CheckCircle2, Search, ShieldCheck, Ticket, Sparkles, ChevronDown } from 'lucide-react'
import { Link, useNavigate } from 'react-router-dom'
import { useAuth } from '../context/useAuth'

const features = [
  {
    icon: Search,
    title: 'Discover events',
    description: 'Find events by name, venue, category, date and ticket price.',
  },
  {
    icon: Ticket,
    title: 'Book with confidence',
    description: 'Reserve your seats and keep track of every booking in one place.',
  },
  {
    icon: ShieldCheck,
    title: 'Stay in control',
    description: 'Manage your bookings and review cancellation details clearly.',
  },
]

function LandingPage() {
  const { user, logout } = useAuth()
  const navigate = useNavigate()
  const dashboardPath = user?.role === 'ADMIN' ? '/admin' : '/dashboard'

  const handleExplore = () => {
    navigate(user ? dashboardPath : '/login')
  }

  const [profileOpen, setProfileOpen] = useState(false)

  const handleLogout = () => {
    setProfileOpen(false)
    logout()
    navigate('/')
  }
  return (
    <div className="min-h-screen overflow-hidden bg-slate-50 text-slate-900">
      <header className="border-b border-slate-200/80 bg-white">
        <nav className="mx-auto flex max-w-7xl items-center justify-between px-5 py-5 sm:px-8">
          <Link to="/" className="flex items-center gap-2.5">
            <span className="flex h-10 w-10 items-center justify-center rounded-xl bg-indigo-600 text-white shadow-lg shadow-slate-300/40">
              <Ticket size={21} />
            </span>
            <span className="text-xl font-bold tracking-tight">evently<span className="text-indigo-600">.</span></span>
          </Link>

          {user ? (
            <div className="relative">
              <button
                type="button"
                onClick={() => setProfileOpen((open) => !open)}
                aria-label="Open account menu"
                aria-expanded={profileOpen}
                className="flex items-center gap-2 rounded-full border border-slate-200 bg-white p-1.5 pr-3 transition hover:border-indigo-200 hover:bg-slate-50"
              >
                <span className="flex h-9 w-9 items-center justify-center rounded-full bg-indigo-600 text-sm font-semibold text-white">
                  {(user.name || user.email || 'U').charAt(0).toUpperCase()}
                </span>
                <ChevronDown size={16} className="text-slate-500" />
              </button>

              {profileOpen && (
                <div className="absolute right-0 top-full z-50 mt-3 w-64 overflow-hidden rounded-2xl border border-slate-200 bg-white shadow-xl shadow-slate-900/10">
                  <div className="border-b border-slate-100 px-4 py-4">
                    <p className="truncate text-sm font-semibold text-slate-900">
                      {user.name || 'Evently member'}
                    </p>
                    <p className="mt-1 truncate text-xs text-slate-500">{user.email}</p>
                    <p className="mt-2 text-xs font-medium capitalize text-indigo-600">
                      {(user.role || 'user').toLowerCase()} account
                    </p>
                  </div>
                  <button
                    type="button"
                    onClick={handleLogout}
                    className="w-full px-4 py-3 text-left text-sm font-medium text-slate-700 transition hover:bg-slate-50 hover:text-red-600"
                  >
                    Sign out
                  </button>
                </div>
              )}
            </div>
          ) : (
            <div className="flex items-center gap-3">
              <Link
                to="/login"
                className="hidden items-center justify-center rounded-xl border border-slate-200 bg-white px-5 py-3.5 text-sm font-semibold text-slate-700 transition hover:border-indigo-200 hover:bg-indigo-50 sm:inline-flex"
              >
                Sign in
              </Link>
              <Link
                to="/register"
                className="inline-flex items-center gap-2 rounded-xl bg-indigo-600 px-6 py-3.5 text-sm font-semibold text-white shadow-lg shadow-slate-300/40 transition hover:-translate-y-0.5 hover:bg-indigo-700"
              >
                Get started <ArrowRight size={16} />
              </Link>
            </div>
          )}
        </nav>
      </header>

      <main>
        <section id="discover" className="relative">
  
  

          <div className="relative mx-auto grid max-w-7xl items-center gap-14 px-5 py-20 sm:px-8 lg:grid-cols-[1.1fr_0.9fr] lg:py-28">
            <div>
              <div className="mb-7 inline-flex items-center gap-2 rounded-full border border-indigo-100 bg-white px-3.5 py-2 text-xs font-semibold text-indigo-700 shadow-sm">
                <Sparkles size={14} />
                Experiences worth looking forward to
              </div>

              <h1 className="max-w-2xl text-5xl font-bold leading-[1.08] tracking-tight text-slate-950 sm:text-6xl lg:text-7xl">
                Make plans.
                <span className="block text-indigo-600">Make memories.</span>
              </h1>

              <p className="mt-7 max-w-xl text-lg leading-8 text-slate-600">
                Discover experiences, find your people and book your next event.
                Everything you need for a smoother event experience, all in one place.
              </p>

              <div className="mt-9 flex flex-wrap gap-3">
                <button
                  type="button"
                  onClick={handleExplore}
                  className="inline-flex items-center gap-2 rounded-xl bg-indigo-600 px-6 py-3.5 text-sm font-semibold text-white shadow-lg shadow-slate-300/40 transition hover:-translate-y-0.5 hover:bg-indigo-700"
                >
                  Explore events <ArrowRight size={17} />
                </button>
                <a href="#features" className="inline-flex items-center rounded-xl border border-slate-200 bg-white px-6 py-3.5 text-sm font-semibold text-slate-700 transition hover:border-indigo-200 hover:text-indigo-700">
                  How it works
                </a>
              </div>

              <div className="mt-10 flex flex-wrap items-center gap-x-6 gap-y-3 text-sm text-slate-500">
                <span className="inline-flex items-center gap-2"><CheckCircle2 size={16} className="text-emerald-600" /> Simple booking</span>
                <span className="inline-flex items-center gap-2"><CheckCircle2 size={16} className="text-emerald-600" /> Secure access</span>
                <span className="inline-flex items-center gap-2"><CheckCircle2 size={16} className="text-emerald-600" /> Booking management</span>
              </div>
            </div>

            <div className="relative mx-auto w-full max-w-lg">
  
              <div className="relative rounded-[2rem] border border-white bg-white p-5 shadow-2xl shadow-indigo-900/10 sm:p-7">
                <div className="flex items-center justify-between">
                  <div>
                    <p className="text-sm font-semibold text-slate-500">Your next experience</p>
                    <p className="mt-1 text-xl font-bold text-slate-900">Starts here.</p>
                  </div>
                  <span className="rounded-xl bg-indigo-50 p-3 text-indigo-600"><CalendarDays size={23} /></span>
                </div>

                <div className="mt-7 rounded-2xl bg-gradient-to-br from-indigo-600 via-indigo-600 to-violet-700 p-6 text-white">
                  <div className="flex items-center gap-2 text-sm font-medium text-indigo-100">
                    <Sparkles size={15} /> Discover something new
                  </div>
                  <p className="mt-12 text-3xl font-bold tracking-tight">Find your next<br />favourite moment.</p>
                  <p className="mt-3 max-w-xs text-sm leading-6 text-indigo-100">Browse events and make every plan count.</p>
                  <div className="mt-7 flex items-center justify-between border-t border-white/20 pt-4">
                    <span className="text-sm text-indigo-100">Your plans, in one place</span>
                    <ArrowRight size={19} />
                  </div>
                </div>

                <div className="mt-5 flex items-center gap-3 rounded-xl border border-slate-100 bg-slate-50 p-4">
                  <span className="rounded-lg bg-emerald-50 p-2.5 text-emerald-600"><ShieldCheck size={20} /></span>
                  <div>
                    <p className="text-sm font-semibold text-slate-800">A smoother booking experience</p>
                    <p className="mt-0.5 text-xs text-slate-500">From discovery to booking management</p>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </section>

        <section id="features" className="border-y border-slate-200 bg-white">
          <div className="mx-auto max-w-7xl px-5 py-20 sm:px-8">
            <div className="mx-auto max-w-2xl text-center">
              <p className="text-sm font-bold uppercase tracking-[0.18em] text-indigo-600">Made for your plans</p>
              <h2 className="mt-3 text-3xl font-bold tracking-tight text-slate-950 sm:text-4xl">Everything in one place</h2>
              <p className="mt-4 leading-7 text-slate-500">A straightforward way to discover events and manage your tickets.</p>
            </div>

            <div className="mt-12 grid gap-5 md:grid-cols-3">
              {features.map(({ icon: Icon, title, description }) => (
                <article key={title} className="rounded-2xl border border-slate-200 bg-white p-7 transition hover:-translate-y-1 hover:border-indigo-200 hover:shadow-xl hover:shadow-slate-200/60">
                  <span className="inline-flex rounded-xl bg-indigo-50 p-3 text-indigo-600"><Icon size={22} /></span>
                  <h3 className="mt-5 text-lg font-bold text-slate-900">{title}</h3>
                  <p className="mt-2 text-sm leading-6 text-slate-500">{description}</p>
                </article>
              ))}
            </div>
          </div>
        </section>

        <section id="get-started" className="mx-auto max-w-7xl px-5 py-16 sm:px-8">
          <div className="flex flex-col items-start justify-between gap-6 rounded-3xl bg-slate-900 px-7 py-10 text-white sm:flex-row sm:items-center sm:px-12">
            <div>
              <p className="text-sm font-semibold text-indigo-300">EVENTLY</p>
              <h2 className="mt-2 text-2xl font-bold tracking-tight sm:text-3xl">Ready to find your next event?</h2>
              <p className="mt-2 text-sm text-slate-400">Your next experience is just around the corner.</p>
            </div>
            <a href="#discover" className="inline-flex shrink-0 items-center gap-2 rounded-xl bg-white px-5 py-3 text-sm font-semibold transition hover:bg-indigo-50" style={{ color: "#0f172a" }}>
              Back to top <ArrowRight size={16} />
            </a>
          </div>
        </section>
      </main>

      <footer className="border-t border-slate-200 bg-white">
        <div className="mx-auto flex max-w-7xl flex-col gap-2 px-5 py-7 text-sm text-slate-500 sm:flex-row sm:items-center sm:justify-between sm:px-8">
          <span className="font-bold tracking-tight text-slate-800">evently<span className="text-indigo-600">.</span></span>
          <span>Discover. Book. Experience.</span>
        </div>
      </footer>
    </div>
  )
}

export default LandingPage