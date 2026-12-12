import { useMemo, useState } from 'react'
import {
  Ticket, CalendarDays, MapPin, Search, LogOut,
  X, Minus, Plus, History, Sparkles,
  ChevronDown,
} from 'lucide-react'
import toast from 'react-hot-toast'
import { api } from '../services/api'
import { useAuth } from '../context/useAuth'
import { useQuery, useQueryClient } from '@tanstack/react-query'

function errorMessage(error) {
  const data = error.response?.data
  if (!data) return error.message || 'Something went wrong.'
  if (typeof data.detail === 'string') return data.detail
  return Object.entries(data)
    .map(([key, value]) => `${key}: ${Array.isArray(value) ? value.join(', ') : value}`)
    .join(' | ')
}

function dateLabel(value) {
  return new Date(value).toLocaleString('en-IN', {
    dateStyle: 'medium',
    timeStyle: 'short',
  })
}

function isUpcoming(value) {
  return new Date(value).getTime() > Date.now()
}

function formatMoney(value) {
  return `\u20B9${Number(value).toFixed(2)}`
}

export default function CustomerDashboard() {
  const { user, logout } = useAuth()
  const [profileOpen, setProfileOpen] = useState(false)
  const queryClient = useQueryClient()
  const [tab, setTab] = useState('events')
  const [filters, setFilters] = useState({
    name: '',
    venue: '',
    category: '',
    date_from: '',
    date_to: '',
    min_price: '',
    max_price: '',
  })
  const [searchParams, setSearchParams] = useState({})
  const [bookingEvent, setBookingEvent] = useState(null)
  const [ticketCount, setTicketCount] = useState(1)
  const [bookingBusy, setBookingBusy] = useState(false)
  const [cancellingId, setCancellingId] = useState(null)

  const {
    data: events = [],
    isLoading: loadingEvents,
  } = useQuery({
    queryKey: ['events', 'search', searchParams],
    queryFn: async () => {
      try {
        const { data } = await api.get('/events/search', { params: searchParams })
        return Array.isArray(data) ? data : []
      } catch (error) {
        toast.error(errorMessage(error))
        throw error
      }
    },
    retry: false,
  })

  const {
    data: bookings = [],
    isLoading: loadingBookings,
  } = useQuery({
    queryKey: ['bookings', 'me'],
    queryFn: async () => {
      try {
        const { data } = await api.get('/bookings/me')
        return Array.isArray(data) ? data : []
      } catch (error) {
        toast.error(errorMessage(error))
        throw error
      }
    },
    retry: false,
  })
  const confirmedBookings = useMemo(
    () => bookings.filter((booking) => booking.status === 'CONFIRMED'),
    [bookings],
  )

  const totalTickets = confirmedBookings.reduce(
    (sum, booking) => sum + Number(booking.tickets), 0,
  )

  function updateFilter(event) {
    const { name, value } = event.target
    setFilters((current) => ({ ...current, [name]: value }))
  }

  function searchEvents(event) {
    event.preventDefault()
    const params = Object.fromEntries(
      Object.entries(filters).filter(([, value]) => value !== ''),
    )
    setSearchParams(params)
  }

  function clearFilters() {
    const empty = {
      name: '', venue: '', category: '',
      date_from: '', date_to: '', min_price: '', max_price: '',
    }
    setFilters(empty)
    setSearchParams(empty)
  }

  async function confirmBooking(event) {
    event.preventDefault()
    if (!bookingEvent || ticketCount < 1) return

    setBookingBusy(true)
    try {
      await api.post(`/events/${bookingEvent.id}/book`, {
        tickets: Number(ticketCount),
      })
      toast.success('Your tickets are booked successfully!')
      setBookingEvent(null)
      setTicketCount(1)
      await Promise.all([
        queryClient.invalidateQueries({ queryKey: ['events', 'search'] }),
        queryClient.invalidateQueries({ queryKey: ['bookings', 'me'] }),
      ])
      setTab('bookings')
    } catch (error) {
      toast.error(errorMessage(error))
      await queryClient.invalidateQueries({ queryKey: ['events', 'search'] })
    } finally {
      setBookingBusy(false)
    }
  }

  async function cancelBooking(booking) {
    const confirmed = window.confirm(
      `Cancel your booking for "${booking.event_name}"?`,
    )
    if (!confirmed) return

    setCancellingId(booking.id)
    try {
      await api.post(`/bookings/${booking.id}/cancel`)
      toast.success('Booking cancelled. Your seats have been released.')
      await Promise.all([
        queryClient.invalidateQueries({ queryKey: ['bookings', 'me'] }),
        queryClient.invalidateQueries({ queryKey: ['events', 'search'] }),
      ])
    } catch (error) {
      toast.error(errorMessage(error))
    } finally {
      setCancellingId(null)
    }
  }

  const inputClass =
    'min-w-0 w-full max-w-full rounded-xl border border-slate-200 bg-white px-3.5 py-2.5 text-sm text-slate-800 outline-none focus:border-indigo-500 focus:ring-4 focus:ring-indigo-500/10'

  return (
    <div className="min-h-screen bg-slate-50">
      <header className="sticky top-0 z-30 border-b border-slate-200 bg-white/90 backdrop-blur">
        <div className="mx-auto flex max-w-7xl items-center justify-between px-5 py-4 lg:px-8">
          <a href="/" className="flex items-center gap-2.5">
            <span className="rounded-xl bg-indigo-600 p-2 text-white">
              <Ticket size={21} />
            </span>
            <span className="text-xl font-bold tracking-tight text-slate-950">evently</span>
          </a>
          <div className="relative">
              <button
                type="button"
                onClick={() => setProfileOpen((open) => !open)}
                aria-label="Open account menu"
                aria-expanded={profileOpen}
                className="flex items-center gap-2 rounded-full border border-slate-200 bg-white p-1.5 pr-3 transition hover:border-indigo-200 hover:bg-slate-50"
              >
                <span className="flex h-9 w-9 items-center justify-center rounded-full bg-indigo-600 text-sm font-semibold text-white">
                  {(user?.name || user?.email || 'U').charAt(0).toUpperCase()}
                </span>
                <ChevronDown size={16} className="text-slate-500" />
              </button>

              {profileOpen && (
                <div className="absolute right-0 top-full z-50 mt-3 w-64 overflow-hidden rounded-2xl border border-slate-200 bg-white shadow-xl shadow-slate-900/10">
                  <div className="border-b border-slate-100 px-4 py-4">
                    <p className="truncate text-sm font-semibold text-slate-900">
                      {user?.name || 'Evently member'}
                    </p>
                    <p className="mt-1 truncate text-xs text-slate-500">{user?.email}</p>
                    <p className="mt-2 text-xs font-medium text-indigo-600">
                      {user?.role === 'ADMIN' ? 'Administrator' : 'Attendee'}
                    </p>
                  </div>
                  <button
                    type="button"
                    onClick={() => {
                      setProfileOpen(false)
                      logout()
                    }}
                    className="w-full px-4 py-3 text-left text-sm font-medium text-slate-700 transition hover:bg-slate-50 hover:text-red-600"
                  >
                    <span className="inline-flex items-center gap-2">
                      <LogOut size={16} /> Sign out
                    </span>
                  </button>
                </div>
              )}
            </div>
        </div>
      </header>

      <main className="mx-auto max-w-7xl px-5 py-9 lg:px-8">
        <section className="relative overflow-hidden rounded-3xl bg-gradient-to-br from-indigo-700 via-indigo-600 to-violet-600 px-6 py-8 text-white shadow-lg sm:px-9 sm:py-10">
          <div className="pointer-events-none absolute -right-10 -top-24 h-64 w-64 rounded-full border-[35px] border-white/10" />
          <div className="relative">
            <span className="inline-flex items-center gap-2 rounded-full bg-white/15 px-3 py-1.5 text-xs font-semibold">
              <Sparkles size={14} /> YOUR EVENT SPACE
            </span>
            <h1 className="mt-4 text-3xl font-bold tracking-tight sm:text-4xl">
              Discover something memorable.
            </h1>
            <p className="mt-3 max-w-xl text-sm leading-6 text-indigo-100 sm:text-base">
              Welcome back, {user?.name || 'there'}. Find events, reserve your seats and keep your tickets organised.
            </p>
          </div>
        </section>

        <section className="mt-6 grid gap-4 sm:grid-cols-3">
          <div className="rounded-2xl border border-slate-200 bg-white p-5">
            <p className="text-sm text-slate-500">Upcoming events</p>
            <p className="mt-2 text-3xl font-bold text-slate-950">{events.length}</p>
          </div>
          <div className="rounded-2xl border border-slate-200 bg-white p-5">
            <p className="text-sm text-slate-500">Confirmed bookings</p>
            <p className="mt-2 text-3xl font-bold text-slate-950">{confirmedBookings.length}</p>
          </div>
          <div className="rounded-2xl border border-slate-200 bg-white p-5">
            <p className="text-sm text-slate-500">Tickets reserved</p>
            <p className="mt-2 text-3xl font-bold text-slate-950">{totalTickets}</p>
          </div>
        </section>

        <div className="mt-8 flex gap-2 border-b border-slate-200">
          <button onClick={() => setTab('events')} className={`inline-flex items-center gap-2 border-b-2 px-4 py-3 text-sm font-semibold ${tab === 'events' ? 'border-indigo-600 text-indigo-700' : 'border-transparent text-slate-500 hover:text-slate-800'}`}>
            <CalendarDays size={17} /> Discover events
          </button>
          <button onClick={() => setTab('bookings')} className={`inline-flex items-center gap-2 border-b-2 px-4 py-3 text-sm font-semibold ${tab === 'bookings' ? 'border-indigo-600 text-indigo-700' : 'border-transparent text-slate-500 hover:text-slate-800'}`}>
            <History size={17} /> My bookings
            {bookings.length > 0 && <span className="rounded-full bg-indigo-50 px-2 py-0.5 text-xs text-indigo-700">{bookings.length}</span>}
          </button>
        </div>

        {tab === 'events' && (
          <>
            <form onSubmit={searchEvents} className="mt-6 min-w-0 overflow-hidden rounded-2xl border border-slate-200 bg-white p-4 shadow-sm sm:p-5">
              <div className="mb-4 flex items-center justify-between">
                <div>
                  <h2 className="font-bold text-slate-900">Find your next event</h2>
                  <p className="mt-1 text-xs text-slate-500">Search and narrow down your choices.</p>
                </div>
                <Search size={20} className="text-indigo-600" />
              </div>
              <div className="grid min-w-0 grid-cols-1 gap-3 sm:grid-cols-2 lg:grid-cols-4">
                <input name="name" value={filters.name} onChange={updateFilter} placeholder="Event name" className={inputClass} />
                <input name="venue" value={filters.venue} onChange={updateFilter} placeholder="Venue" className={inputClass} />
                <input name="category" value={filters.category} onChange={updateFilter} placeholder="Category" className={inputClass} />
                <input name="date_from" type="date" value={filters.date_from} onChange={updateFilter} className={inputClass} aria-label="From date" />
                <input name="date_to" type="date" value={filters.date_to} onChange={updateFilter} className={inputClass} aria-label="To date" />
                <input name="min_price" type="number" min="0" step="0.01" value={filters.min_price} onChange={updateFilter} placeholder="Minimum price &#8377;" className={inputClass} />
                <input name="max_price" type="number" min="0" step="0.01" value={filters.max_price} onChange={updateFilter} placeholder="Maximum price &#8377;" className={inputClass} />
                <div className="flex min-w-0 gap-2">
                  <button type="submit" className="min-w-0 flex-1 rounded-xl bg-indigo-600 px-4 py-2.5 text-sm font-semibold text-white hover:bg-indigo-700">Search</button>
                  <button type="button" onClick={clearFilters} className="shrink-0 rounded-xl border border-slate-200 px-3 text-sm font-semibold text-slate-600 hover:bg-slate-50">Clear</button>
                </div>
              </div>
            </form>

            <div className="mt-7 flex items-center justify-between">
              <div>
                <h2 className="text-xl font-bold text-slate-950">Upcoming events</h2>
                <p className="mt-1 text-sm text-slate-500">{events.length} event{events.length === 1 ? '' : 's'} found</p>
              </div>
            </div>

            {loadingEvents ? (
              <div className="py-16 text-center text-sm text-slate-500">Finding events...</div>
            ) : events.length === 0 ? (
              <div className="mt-5 rounded-2xl border border-slate-200 bg-white px-6 py-16 text-center">
                <CalendarDays size={30} className="mx-auto text-slate-300" />
                <h3 className="mt-3 font-semibold text-slate-900">No events found</h3>
                <p className="mt-1 text-sm text-slate-500">Try changing your filters or check back soon.</p>
              </div>
            ) : (
              <div className="mt-5 grid gap-5 md:grid-cols-2 xl:grid-cols-3">
                {events.map((event) => {
                  const canBook = isUpcoming(event.start_at) && Number(event.available_seats) > 0
                  return (
                    <article key={event.id} className="flex flex-col overflow-hidden rounded-2xl border border-slate-200 bg-white shadow-sm transition hover:-translate-y-0.5 hover:shadow-md">
                      <div className="flex h-32 items-center justify-center bg-gradient-to-br from-indigo-100 via-violet-50 to-slate-100">
                        <Ticket size={42} className="text-indigo-400" />
                      </div>
                      <div className="flex flex-1 flex-col p-5">
                        <div className="flex items-start justify-between gap-2">
                          <span className="rounded-full bg-indigo-50 px-2.5 py-1 text-xs font-semibold text-indigo-700">{event.category}</span>
                          <span className="text-xs text-slate-400">{event.event_code}</span>
                        </div>
                        <h3 className="mt-3 text-lg font-bold text-slate-950">{event.name}</h3>
                        <p className="mt-2 line-clamp-2 min-h-10 text-sm leading-5 text-slate-500">{event.description || 'Join us for this upcoming event.'}</p>
                        <div className="mt-4 space-y-2 text-sm text-slate-500">
                          <p className="flex items-center gap-2"><CalendarDays size={15} className="shrink-0 text-indigo-500" />{dateLabel(event.start_at)}</p>
                          <p className="flex items-center gap-2"><MapPin size={15} className="shrink-0 text-indigo-500" />{event.venue}</p>
                          <p className="flex items-center gap-2"><Ticket size={15} className="shrink-0 text-indigo-500" />{event.available_seats} seats available</p>
                        </div>
                        <div className="mt-auto flex items-center justify-between gap-3 border-t border-slate-100 pt-4 mt-5">
                          <div>
                            <p className="text-xs text-slate-400">Ticket price</p>
                            <p className="text-xl font-bold text-slate-950">{formatMoney(event.ticket_price)}</p>
                          </div>
                          <button disabled={!canBook} onClick={() => { setBookingEvent(event); setTicketCount(1) }} className="rounded-xl bg-indigo-600 px-4 py-2.5 text-sm font-semibold text-white hover:bg-indigo-700 disabled:cursor-not-allowed disabled:bg-slate-300">
                            {!isUpcoming(event.start_at) ? 'Event started' : event.available_seats < 1 ? 'Sold out' : 'Book tickets'}
                          </button>
                        </div>
                      </div>
                    </article>
                  )
                })}
              </div>
            )}
          </>
        )}

        {tab === 'bookings' && (
          <section className="mt-6">
            <div className="mb-5">
              <h2 className="text-xl font-bold text-slate-950">Your bookings</h2>
              <p className="mt-1 text-sm text-slate-500">Your booking history and ticket details.</p>
            </div>
            {loadingBookings ? (
              <div className="py-16 text-center text-sm text-slate-500">Loading your bookings...</div>
            ) : bookings.length === 0 ? (
              <div className="rounded-2xl border border-slate-200 bg-white px-6 py-16 text-center">
                <Ticket size={30} className="mx-auto text-slate-300" />
                <h3 className="mt-3 font-semibold text-slate-900">No bookings yet</h3>
                <p className="mt-1 text-sm text-slate-500">Discover an event and reserve your first ticket.</p>
                <button onClick={() => setTab('events')} className="mt-5 rounded-xl bg-indigo-600 px-4 py-2.5 text-sm font-semibold text-white">Explore events</button>
              </div>
            ) : (
              <div className="space-y-4">
                {bookings.map((booking) => {
                  const cancellable = booking.status === 'CONFIRMED' && isUpcoming(
                    events.find((event) => event.id === booking.event)?.start_at ||
                    booking.event_start_at ||
                    '2000-01-01',
                  )
                  return (
                    <article key={booking.id} className="flex flex-col gap-4 rounded-2xl border border-slate-200 bg-white p-5 sm:flex-row sm:items-center sm:justify-between">
                      <div className="min-w-0">
                        <div className="flex flex-wrap items-center gap-2">
                          <h3 className="font-bold text-slate-900">{booking.event_name}</h3>
                          <span className={`rounded-full px-2.5 py-1 text-xs font-semibold ${booking.status === 'CONFIRMED' ? 'bg-emerald-50 text-emerald-700' : 'bg-slate-100 text-slate-600'}`}>{booking.status}</span>
                        </div>
                        <p className="mt-1 text-xs text-slate-400">{booking.event_code} · Booking #{booking.id}</p>
                        <div className="mt-3 flex flex-wrap gap-x-5 gap-y-2 text-sm text-slate-500">
                          <span>{booking.tickets} ticket{booking.tickets === 1 ? '' : 's'}</span>
                          <span>Booked {dateLabel(booking.booked_at)}</span>
                        </div>
                      </div>
                      <div className="flex items-center justify-between gap-4 border-t border-slate-100 pt-4 sm:border-0 sm:pt-0">
                        <div>
                          <p className="text-xs text-slate-400">Total paid</p>
                          <p className="text-lg font-bold text-slate-950">{formatMoney(booking.total_price)}</p>
                        </div>
                        {cancellable && (
                          <button disabled={cancellingId === booking.id} onClick={() => cancelBooking(booking)} className="rounded-xl border border-rose-200 px-3.5 py-2.5 text-sm font-semibold text-rose-600 hover:bg-rose-50 disabled:opacity-50">
                            {cancellingId === booking.id ? 'Cancelling...' : 'Cancel booking'}
                          </button>
                        )}
                      </div>
                    </article>
                  )
                })}
              </div>
            )}
          </section>
        )}
      </main>

      {bookingEvent && (
        <div className="fixed inset-0 z-50 flex items-center justify-center overflow-y-auto bg-slate-950/50 p-4 backdrop-blur-sm">
          <form onSubmit={confirmBooking} className="my-5 w-full max-w-md rounded-2xl bg-white p-6 shadow-2xl">
            <div className="flex items-start justify-between">
              <div>
                <p className="text-xs font-semibold uppercase tracking-wider text-indigo-600">Reserve your seats</p>
                <h2 className="mt-1 text-xl font-bold text-slate-950">{bookingEvent.name}</h2>
              </div>
              <button type="button" onClick={() => setBookingEvent(null)} className="rounded-lg p-2 text-slate-500 hover:bg-slate-100"><X size={19} /></button>
            </div>
            <div className="mt-4 space-y-2 rounded-xl bg-slate-50 p-4 text-sm text-slate-600">
              <p className="flex items-center gap-2"><CalendarDays size={15} />{dateLabel(bookingEvent.start_at)}</p>
              <p className="flex items-center gap-2"><MapPin size={15} />{bookingEvent.venue}</p>
              <p className="flex items-center gap-2"><Ticket size={15} />{bookingEvent.available_seats} seats remaining</p>
            </div>
            <label className="mt-5 block text-sm font-semibold text-slate-700">Number of tickets</label>
            <div className="mt-2 flex items-center gap-4">
              <button type="button" disabled={ticketCount <= 1} onClick={() => setTicketCount((count) => Math.max(1, count - 1))} className="rounded-xl border border-slate-200 p-2.5 text-slate-700 disabled:opacity-40"><Minus size={17} /></button>
              <span className="min-w-8 text-center text-xl font-bold text-slate-950">{ticketCount}</span>
              <button type="button" disabled={ticketCount >= Number(bookingEvent.available_seats)} onClick={() => setTicketCount((count) => Math.min(Number(bookingEvent.available_seats), count + 1))} className="rounded-xl border border-slate-200 p-2.5 text-slate-700 disabled:opacity-40"><Plus size={17} /></button>
            </div>
            <div className="mt-5 flex items-center justify-between border-t border-slate-100 pt-4">
              <div>
                <p className="text-xs text-slate-400">Total amount</p>
                <p className="text-2xl font-bold text-slate-950">{formatMoney(Number(bookingEvent.ticket_price) * ticketCount)}</p>
              </div>
              <button disabled={bookingBusy || ticketCount < 1 || ticketCount > Number(bookingEvent.available_seats)} className="rounded-xl bg-indigo-600 px-5 py-3 text-sm font-semibold text-white hover:bg-indigo-700 disabled:opacity-50">
                {bookingBusy ? 'Confirming...' : 'Confirm booking'}
              </button>
            </div>
            <p className="mt-3 text-xs leading-5 text-slate-400">Your booking is confirmed only after the server successfully reserves the seats.</p>
          </form>
        </div>
      )}
    </div>
  )
}