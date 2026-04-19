import { useEffect } from 'react'

// ── Spinner ──────────────────────────────────────────────────────────────────
export function Spinner({ lg }) {
  return <div className={`spinner${lg ? ' spinner-lg' : ''}`} />
}

// ── Alert ────────────────────────────────────────────────────────────────────
export function Alert({ type = 'error', children }) {
  const icons = { error: '✕', success: '✓', info: 'ℹ' }
  return (
    <div className={`alert alert-${type}`}>
      <span style={{ fontWeight: 700, fontSize: 16, lineHeight: 1 }}>{icons[type]}</span>
      <span>{children}</span>
    </div>
  )
}

// ── Badge ────────────────────────────────────────────────────────────────────
export function Badge({ status }) {
  const labels = {
    booked: 'Booked', confirmed: 'Confirmed', completed: 'Completed',
    cancelled: 'Cancelled', rescheduled: 'Rescheduled', pending: 'Pending',
    available: 'Available', admin: 'Admin', doctor: 'Doctor', patient: 'Patient',
  }
  return <span className={`badge badge-${status}`}>{labels[status] || status}</span>
}

// ── Modal ─────────────────────────────────────────────────────────────────────
export function Modal({ title, onClose, children, footer }) {
  useEffect(() => {
    const h = (e) => { if (e.key === 'Escape') onClose() }
    document.addEventListener('keydown', h)
    return () => document.removeEventListener('keydown', h)
  }, [onClose])
  return (
    <div className="modal-overlay" onClick={(e) => e.target === e.currentTarget && onClose()}>
      <div className="modal">
        <div className="modal-header">
          <div className="modal-title">{title}</div>
          <button className="modal-close" onClick={onClose}>✕</button>
        </div>
        <div className="modal-body">{children}</div>
        {footer && <div className="modal-footer">{footer}</div>}
      </div>
    </div>
  )
}

// ── Empty State ───────────────────────────────────────────────────────────────
export function Empty({ icon, title, text, action }) {
  return (
    <div className="empty">
      <div className="empty-icon">{icon}</div>
      <div className="empty-title">{title}</div>
      <div className="empty-text">{text}</div>
      {action}
    </div>
  )
}

// ── Pagination ────────────────────────────────────────────────────────────────
export function Pagination({ page, pages, onPage }) {
  if (pages <= 1) return null
  return (
    <div style={{ padding: '12px 20px', display: 'flex', gap: 8, justifyContent: 'center', borderTop: '1px solid var(--bor)' }}>
      {Array.from({ length: Math.min(pages, 8) }, (_, i) => (
        <button key={i + 1} className={`btn btn-sm ${page === i + 1 ? 'btn-primary' : 'btn-ghost'}`}
          onClick={() => onPage(i + 1)}>{i + 1}</button>
      ))}
    </div>
  )
}

// ── Confirm action button ──────────────────────────────────────────────────────
export function ActionBtn({ label, action, onDone, cls = 'btn-danger' }) {
  const [loading, setLoading] = [false, () => {}]
  async function run() {
    try { await action(); onDone?.() } catch {}
  }
  return (
    <button className={`btn btn-sm ${cls}`} onClick={run}>{label}</button>
  )
}
