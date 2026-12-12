import { useState, useEffect } from 'react'
import WardCard from './WardCard'

export default function App() {
  const [wards, setWards] = useState([])     // list of wards from the API
  const [message, setMessage] = useState('') // success or error text

  // ask the backend for all wards
  async function loadWards() {
    try {
      const response = await fetch('/api/beds')
      if (!response.ok) throw new Error()
      setWards(await response.json())   // saving it makes the page redraw
    } catch {
      setMessage('Could not load wards')
    }
  }

  // runs once, when the page opens
  useEffect(() => {
    loadWards()
  }, [])

  // send the new occupied number to the backend
  async function updateWard(id, value) {
    if (value === '') {
      setMessage('Enter a number')
      return
    }
    try {
      const response = await fetch('/api/update-bed-status', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ id: id, occupied_beds: Number(value) }),
      })
      const result = await response.json()
      setMessage(result.message || result.error)
      if (response.ok) loadWards()   // refresh the cards
    } catch {
      setMessage('Could not reach the server')
    }
  }
    // delete a ward after asking "are you sure?"
  async function deleteWard(id, name) {
    // confirm() shows an OK / Cancel box; Cancel stops here
    if (!window.confirm(`Delete ward "${name}"? This cannot be undone.`)) return

    try {
      const response = await fetch(`/api/beds/${id}`, { method: 'DELETE' })
      if (response.ok) {
        setMessage('')
        loadWards()                // redraw without the deleted ward
      } else {
        const result = await response.json()
        setMessage(result.error)
      }
    } catch {
      setMessage('Could not reach the server')
    }
  }
    // count wards above 90% for the summary bar
  const criticalCount = wards.filter(
    (w) => (w.occupied_beds / w.total_beds) * 100 > 90
  ).length
    return (
    <div className="page">
      <h1>Hospital Bed Availability</h1>

      {/* summary bar */}
      <p className="summary">
        {wards.length} wards · <strong>{criticalCount} critical</strong>
      </p>

      {/* shows "Updated" or an error */}
      <p className="message" role="status">{message}</p>

      <div className="wards">
        {wards.map((ward) => (
          <WardCard key={ward.id} ward={ward} onUpdate={updateWard} onDelete={deleteWard} />
        ))}
      </div>
    </div>
  )
}