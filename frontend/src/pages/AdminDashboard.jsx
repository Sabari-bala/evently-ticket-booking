import { useMemo, useState } from 'react'
import {
  CalendarDays, MapPin, Ticket, Plus, Pencil, Trash2,
  Users, Search, LogOut, X, Armchair,
  ChevronDown,
} from 'lucide-react'
import toast from 'react-hot-toast'
import { api } from '../services/api'
import { useAuth } from '../context/useAuth'
import { useQuery } from '@tanstack/react-query'

const emptyForm = {
  event_code: '',
  name: '',
  description: '',
  venue: '',
  category: '',
  start_at: '',
  ticket_price: '',
  total_seats: '',
  available_seats: '',
}

function toLocalDateTime(value) {
  if (!value) return ''
  const date = new Date(value)
  const local = new Date(date.getTime() - date.getTimezoneOffset() * 60000)
  return local.toISOString().slice(0, 16)
}

function getErrorMessage(error) {
  const data = error.response?.data
  if (!data) return error.message || 'Something went wrong.'

  if (typeof data.detail === 'string') return data.detail

  return Object.entries(data)
    .map(([field, messages]) =>
      `${field}: ${Array.isArray(messages) ? messages.join(', ') : messages}`,
    )
    .join(' | ') || 'Request failed.'
}

function formatDate(value) {
  return new Date(value).toLocaleString('en-IN', {
    dateStyle: 'medium',
    timeStyle: 'short',
  })
}

function StatCard({ label, value, icon: Icon }) {
  return (
    <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
      <div className="flex items-center justify-between">
        <p className="text-sm font-medium text-slate-500">{label}</p>
        <span className="rounded-xl bg-indigo-50 p-2.5 text-indigo-600">
          <Icon size={19} />
        </span>
      </div>
      <p className="mt-3 text-3xl font-bold tracking-tight text-slate-950">{value}</p>
    </div>
  )
}

export default function AdminDashboard() {
  const { user, logout } = useAuth()
  const [profileOpen, setProfileOpen] = useState(false)
  const [search, setSearch] = useState('')
  const [showForm, setShowForm] = useState(false)
  const [editing, setEditing] = useState(null)
  const [saving, setSaving] = useState(false)
  const [form, setForm] = useState(emptyForm)
  const [seatEvent, setSeatEvent] = useState(null)
  const [seatCount, setSeatCount] = useState('')
  const [addingSeats, setAddingSeats] = useState(false)

  const {
    data: events = [],
    isLoading: loading,
    refetch: refetchEvents,
  } = useQuery({
    queryKey: ['events', 'admin'],
    queryFn: async () => {
      try {
        const { data } = await api.get('/events')
        return Array.isArray(data) ? data : []
      } catch (error) {
        toast.error(getErrorMessage(error))
        throw error
      }
    },
    retry: false,
  })
  const filteredEvents = useMemo(() => {
    const query = search.trim().toLowerCase()
    if (!query) return events

    return events.filter((event) =>
      [event.name, event.event_code, event.venue, event.category]
        .some((value) => value?.toLowerCase().includes(query)),
    )
  }, [events, search])

  const totalSeats = events.reduce((sum, event) => sum + Number(event.total_seats), 0)
  const availableSeats = events.reduce((sum, event) => sum + Number(event.available_seats), 0)

  function openCreate() {
    setEditing(null)
    setForm(emptyForm)
    setShowForm(true)
  }

  function openEdit(event) {
    setEditing(event)
    setForm({
      event_code: event.event_code,
      name: event.name,
      description: event.description || '',
      venue: event.venue,
      category: event.category,
      start_at: toLocalDateTime(event.start_at),
      ticket_price: event.ticket_price,
      total_seats: event.total_seats,
      available_seats: event.available_seats,
    })
    setShowForm(true)
  }

  function updateField(event) {
    const { name, value } = event.target
    setForm((current) => ({ ...current, [name]: value }))
  }

  async function saveEvent(event) {
    event.preventDefault()
    setSaving(true)

    const payload = {
      ...form,
      start_at: new Date(form.start_at).toISOString(),
      ticket_price: Number(form.ticket_price).toFixed(2),
      total_seats: Number(form.total_seats),
      available_seats: Number(form.available_seats),
    }

    try {
      if (editing) {
        await api.put(`/events/${editing.id}`, payload)
        toast.success('Event updated successfully.')
      } else {
        await api.post('/events', payload)
        toast.success('Event created successfully.')
      }

      setShowForm(false)
      setEditing(null)
      setForm(emptyForm)
      await refetchEvents()
    } catch (error) {
      toast.error(getErrorMessage(error))
    } finally {
      setSaving(false)
    }
  }

  async function deleteEvent(event) {
    const confirmed = window.confirm(
      `Delete "${event.name}"? This action cannot be undone.`,
    )
    if (!confirmed) return

    try {
      await api.delete(`/events/${event.id}`)
      toast.success('Event deleted.')
      await refetchEvents()
    } catch (error) {
      toast.error(getErrorMessage(error))
    }
  }

  async function submitSeats(event) {
    event.preventDefault()
    if (!seatEvent || Number(seatCount) < 1) return

    setAddingSeats(true)
    try {
      await api.post(`/events/${seatEvent.id}/add-seats`, {
        seats: Number(seatCount),
      })
      toast.success(`${seatCount} seats added successfully.`)
      setSeatEvent(null)
      setSeatCount('')
      await refetchEvents()
    } catch (error) {
      toast.error(getErrorMessage(error))
    } finally {
      setAddingSeats(false)
    }
  }

  const inputClass =
    'mt-1.5 w-full rounded-xl border border-slate-200 bg-white px-3.5 py-3 text-sm text-slate-900 outline-none transition placeholder:text-slate-400 focus:border-indigo-500 focus:ring-4 focus:ring-indigo-500/10'

  return (
    <div className="min-h-screen bg-slate-50">
      <header className="sticky top-0 z-30 border-b border-slate-200 bg-white/90 backdrop-blur">
        <div className="mx-auto flex max-w-7xl items-center justify-between px-5 py-4 lg:px-8">
          <a href="/" className="flex items-center gap-2.5">
            <span className="rounded-xl bg-indigo-600 p-2 text-white">
              <Ticket size={21} />
            </span>
            <span className="text-xl font-bold tracking-tight text-slate-950">evently</span>
            <span className="ml-1 rounded-full bg-indigo-50 px-2.5 py-1 text-xs font-semibold text-indigo-700">ADMIN</span>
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
        <div className="flex flex-col justify-between gap-5 sm:flex-row sm:items-end">
          <div>
            <p className="text-sm font-semibold text-indigo-600">ADMINISTRATION</p>
            <h1 className="mt-2 text-3xl font-bold tracking-tight text-slate-950">Event management</h1>
            <p className="mt-2 text-sm text-slate-500">Create events, manage ticket inventory and keep everything organised.</p>
          </div>
          <button onClick={openCreate} className="inline-flex items-center justify-center gap-2 rounded-xl bg-indigo-600 px-5 py-3 text-sm font-semibold text-white shadow-sm hover:bg-indigo-700">
            <Plus size={18} /> Create event
          </button>
        </div>

        <section className="mt-8 grid gap-4 sm:grid-cols-3">
          <StatCard label="Upcoming events" value={events.length} icon={CalendarDays} />
          <StatCard label="Total ticket capacity" value={totalSeats.toLocaleString('en-IN')} icon={Users} />
          <StatCard label="Available tickets" value={availableSeats.toLocaleString('en-IN')} icon={Armchair} />
        </section>

        <section className="mt-8 overflow-hidden rounded-2xl border border-slate-200 bg-white shadow-sm">
          <div className="flex flex-col gap-4 border-b border-slate-100 p-5 sm:flex-row sm:items-center sm:justify-between">
            <div>
              <h2 className="text-lg font-bold text-slate-900">Your events</h2>
              <p className="mt-1 text-sm text-slate-500">Manage your upcoming event listings.</p>
            </div>
            <div className="flex gap-2">
              <div className="relative min-w-0 flex-1 sm:w-64">
                <Search size={17} className="absolute left-3 top-1/2 -translate-y-1/2 text-slate-400" />
                <input value={search} onChange={(event) => setSearch(event.target.value)} placeholder="Search events..." className="w-full rounded-xl border border-slate-200 py-2.5 pl-9 pr-3 text-sm outline-none focus:border-indigo-500" />
              </div>
            </div>
          </div>

          {loading ? (
            <div className="p-14 text-center text-sm text-slate-500">Loading events...</div>
          ) : filteredEvents.length === 0 ? (
            <div className="px-6 py-16 text-center">
              <span className="mx-auto flex h-14 w-14 items-center justify-center rounded-2xl bg-indigo-50 text-indigo-600">
                <CalendarDays size={25} />
              </span>
              <h3 className="mt-4 font-semibold text-slate-900">{search ? 'No matching events' : 'No events created yet'}</h3>
              <p className="mt-1 text-sm text-slate-500">{search ? 'Try another search term.' : 'Create your first event to get started.'}</p>
              {!search && <button onClick={openCreate} className="mt-5 rounded-xl bg-indigo-600 px-4 py-2.5 text-sm font-semibold text-white hover:bg-indigo-700">Create your first event</button>}
            </div>
          ) : (
            <div className="divide-y divide-slate-100">
              {filteredEvents.map((event) => (
                <article key={event.id} className="flex flex-col gap-4 p-5 transition hover:bg-slate-50/70 lg:flex-row lg:items-center lg:justify-between">
                  <div className="min-w-0 flex-1">
                    <div className="flex flex-wrap items-center gap-2">
                      <h3 className="font-bold text-slate-900">{event.name}</h3>
                      <span className="rounded-full bg-indigo-50 px-2.5 py-1 text-xs font-semibold text-indigo-700">{event.event_code}</span>
                      <span className="rounded-full bg-slate-100 px-2.5 py-1 text-xs font-medium text-slate-600">{event.category}</span>
                    </div>
                    {event.description && (
                      <p className="mt-2 max-w-3xl text-sm leading-6 text-slate-600">
                        {event.description}
                      </p>
                    )}
                    <div className="mt-3 flex flex-wrap gap-x-5 gap-y-2 text-sm text-slate-500">
                      <span className="inline-flex items-center gap-1.5"><CalendarDays size={15} />{formatDate(event.start_at)}</span>
                      <span className="inline-flex items-center gap-1.5"><MapPin size={15} />{event.venue}</span>
                      <span className="inline-flex items-center gap-1.5"><Ticket size={15} />₹{Number(event.ticket_price).toFixed(2)}</span>
                    </div>
                    <div className="mt-3 flex flex-wrap gap-4 text-xs font-medium text-slate-500">
                      <span>{event.available_seats} available</span>
                      <span>{event.total_seats} total seats</span>
                    </div>
                  </div>
                  <div className="flex flex-wrap items-center gap-2">
                    <button onClick={() => { setSeatEvent(event); setSeatCount('') }} className="inline-flex items-center gap-1.5 rounded-lg border border-slate-200 px-3 py-2 text-xs font-semibold text-slate-700 hover:border-indigo-200 hover:bg-indigo-50 hover:text-indigo-700">
                      <Plus size={14} /> Add seats
                    </button>
                    <button onClick={() => openEdit(event)} className="inline-flex items-center gap-1.5 rounded-lg border border-slate-200 px-3 py-2 text-xs font-semibold text-slate-700 hover:bg-slate-100">
                      <Pencil size={14} /> Edit
                    </button>
                    <button onClick={() => deleteEvent(event)} className="inline-flex items-center gap-1.5 rounded-lg border border-rose-100 px-3 py-2 text-xs font-semibold text-rose-600 hover:bg-rose-50">
                      <Trash2 size={14} /> Delete
                    </button>
                  </div>
                </article>
              ))}
            </div>
          )}
        </section>
      </main>

      {showForm && (
        <div className="fixed inset-0 z-50 flex items-start justify-center overflow-y-auto bg-slate-950/50 p-4 backdrop-blur-sm">
          <div className="my-6 w-full max-w-2xl rounded-2xl bg-white shadow-2xl">
            <div className="flex items-center justify-between border-b border-slate-100 px-6 py-5">
              <div>
                <h2 className="text-xl font-bold text-slate-950">{editing ? 'Edit event' : 'Create an event'}</h2>
                <p className="mt-1 text-sm text-slate-500">Enter the event details and ticket inventory.</p>
              </div>
              <button onClick={() => setShowForm(false)} className="rounded-lg p-2 text-slate-500 hover:bg-slate-100"><X size={20} /></button>
            </div>
            <form onSubmit={saveEvent} className="grid gap-4 p-6 sm:grid-cols-2">
              <label className="text-sm font-medium text-slate-700">Event code<input required maxLength={30} name="event_code" value={form.event_code} onChange={updateField} className={inputClass} placeholder="EVT-2026-001" /></label>
              <label className="text-sm font-medium text-slate-700">Event name<input required name="name" value={form.name} onChange={updateField} className={inputClass} placeholder="Tech Summit 2026" /></label>
              <label className="text-sm font-medium text-slate-700">Category<input required name="category" value={form.category} onChange={updateField} className={inputClass} placeholder="Technology" /></label>
              <label className="text-sm font-medium text-slate-700">Venue<input required name="venue" value={form.venue} onChange={updateField} className={inputClass} placeholder="Chennai Trade Centre" /></label>
              <label className="text-sm font-medium text-slate-700 sm:col-span-2">Description<textarea name="description" value={form.description} onChange={updateField} rows={3} className={inputClass} placeholder="Tell attendees what this event is about..." /></label>
              <label className="text-sm font-medium text-slate-700">Event date and time<input required type="datetime-local" name="start_at" value={form.start_at} onChange={updateField} className={inputClass} /></label>
              <label className="text-sm font-medium text-slate-700">Ticket price (₹)<input required type="number" min="0.01" step="0.01" name="ticket_price" value={form.ticket_price} onChange={updateField} className={inputClass} placeholder="499.00" /></label>
              <label className="text-sm font-medium text-slate-700">Total seats<input required type="number" min="1" name="total_seats" value={form.total_seats} onChange={updateField} className={inputClass} placeholder="100" /></label>
              <label className="text-sm font-medium text-slate-700">Available seats<input required type="number" min="0" name="available_seats" value={form.available_seats} onChange={updateField} className={inputClass} placeholder="100" /></label>
              <div className="flex justify-end gap-3 border-t border-slate-100 pt-5 sm:col-span-2">
                <button type="button" onClick={() => setShowForm(false)} className="rounded-xl border border-slate-200 px-4 py-2.5 text-sm font-semibold text-slate-600 hover:bg-slate-50">Cancel</button>
                <button disabled={saving} type="submit" className="rounded-xl bg-indigo-600 px-5 py-2.5 text-sm font-semibold text-white hover:bg-indigo-700 disabled:opacity-60">{saving ? 'Saving...' : editing ? 'Save changes' : 'Create event'}</button>
              </div>
            </form>
          </div>
        </div>
      )}

      {seatEvent && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-950/50 p-4 backdrop-blur-sm">
          <form onSubmit={submitSeats} className="w-full max-w-md rounded-2xl bg-white p-6 shadow-2xl">
            <div className="flex items-start justify-between">
              <div>
                <h2 className="text-xl font-bold text-slate-950">Add ticket seats</h2>
                <p className="mt-1 text-sm text-slate-500">{seatEvent.name}</p>
              </div>
              <button type="button" onClick={() => setSeatEvent(null)} className="rounded-lg p-2 text-slate-500 hover:bg-slate-100"><X size={19} /></button>
            </div>
            <p className="mt-4 rounded-xl bg-indigo-50 p-3 text-sm text-indigo-800">Current inventory: {seatEvent.available_seats} available of {seatEvent.total_seats} total seats.</p>
            <label className="mt-5 block text-sm font-medium text-slate-700">Number of additional seats<input autoFocus required type="number" min="1" step="1" value={seatCount} onChange={(event) => setSeatCount(event.target.value)} className={inputClass} placeholder="e.g. 50" /></label>
            <div className="mt-6 flex justify-end gap-3">
              <button type="button" onClick={() => setSeatEvent(null)} className="rounded-xl border border-slate-200 px-4 py-2.5 text-sm font-semibold text-slate-600">Cancel</button>
              <button disabled={addingSeats || Number(seatCount) < 1} className="rounded-xl bg-indigo-600 px-5 py-2.5 text-sm font-semibold text-white hover:bg-indigo-700 disabled:opacity-60">{addingSeats ? 'Adding...' : 'Add seats'}</button>
            </div>
          </form>
        </div>
      )}
    </div>
  )
}