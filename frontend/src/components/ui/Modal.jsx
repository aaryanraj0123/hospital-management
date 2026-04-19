import { useEffect } from 'react'

export function Modal({ title, onClose, children, footer }) {
  useEffect(() => {
    const h = (e) => { if (e.key === 'Escape') onClose() }
    document.addEventListener('keydown', h)
    return () => document.removeEventListener('keydown', h)
  }, [onClose])

  return (
    <div className="overlay" onClick={e => e.target === e.currentTarget && onClose()}>
      <div className="modal">
        <div className="mh">
          <div className="mt2">{title}</div>
          <button className="mx2" onClick={onClose}>✕</button>
        </div>
        <div className="mb2c">{children}</div>
        {footer && <div className="mf2">{footer}</div>}
      </div>
    </div>
  )
}
