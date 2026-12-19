import { useEffect, useRef } from 'react'
export default function ConfirmDialog({ open, title, message, confirmLabel = 'Confirm', danger = false, onConfirm, onCancel }) {
  const cancelRef = useRef(null)
  useEffect(() => {
    if (open) cancelRef.current?.focus()
  }, [open])
  if (!open) return null
  function handleKey(event) { if (event.key === 'Escape') onCancel() }
  return <div className="modal-backdrop" role="presentation" onKeyDown={handleKey}>
    <div className="modal" role="dialog" aria-modal="true" aria-labelledby="confirm-title">
      <h2 id="confirm-title">{title}</h2><p>{message}</p>
      <div className="modal__actions">
        <button ref={cancelRef} type="button" className="btn btn--secondary" onClick={onCancel}>Cancel</button>
        <button type="button" className={`btn ${danger ? 'btn--danger' : ''}`} onClick={onConfirm}>{confirmLabel}</button>
      </div>
    </div>
  </div>
}
