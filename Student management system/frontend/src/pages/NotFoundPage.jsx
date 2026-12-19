import { Link } from 'react-router-dom'
export default function NotFoundPage() { return <main className="not-found"><h1>Page not found</h1><p>The requested page does not exist.</p><Link className="btn btn--primary" to="/">Go home</Link></main> }
