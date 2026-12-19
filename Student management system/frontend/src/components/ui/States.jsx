export function Spinner() { return <div className="spinner" role="status"><span className="sr-only">Loading</span></div> }
export function ErrorMessage({ message, onRetry }) {
  return <div className="error-message" role="alert"><span>{message}</span>{onRetry && <button type="button" className="btn btn--secondary" onClick={onRetry}>Retry</button>}</div>
}
export function EmptyState({ title, message, action }) {
  return <div className="empty-state"><h2>{title}</h2>{message && <p>{message}</p>}{action}</div>
}
