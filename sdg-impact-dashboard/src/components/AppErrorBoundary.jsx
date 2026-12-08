import { Component } from 'react'

export default class AppErrorBoundary extends Component {
  state = { failed: false }

  static getDerivedStateFromError() {
    return { failed: true }
  }

  componentDidCatch(error) {
    console.error('[SDG Dashboard] Render failed', error)
  }

  render() {
    if (!this.state.failed) return this.props.children
    return (
      <main role="alert" className="mx-auto max-w-lg p-8">
        <h1 className="text-xl font-semibold">The dashboard could not be displayed</h1>
        <p className="my-4">Reload the page. If the issue continues, look for an SDG Dashboard error in the browser console.</p>
        <button className="rounded bg-blue-700 px-4 py-2 text-white" onClick={() => window.location.reload()}>
          Reload dashboard
        </button>
      </main>
    )
  }
}
