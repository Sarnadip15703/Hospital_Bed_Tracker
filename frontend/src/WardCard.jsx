import { useState } from 'react'

export default function WardCard({ ward, onUpdate ,onDelete}) {
  const [value, setValue] = useState(ward.occupied_beds)

  // business logic: occupancy percentage
  const percent = (ward.occupied_beds / ward.total_beds) * 100
  const critical = percent > 90
  const free = ward.total_beds - ward.occupied_beds   // beds still available

  return (
    <div className={critical ? 'card critical' : 'card'}>
      <div className="card-top">
        <h2>{ward.ward_name}</h2>
        {/* text label too, so meaning isn't shown by colour alone */}
        <span className="badge">{critical ? 'CRITICAL' : 'OK'}</span>
      </div>

      <p className="percent">{percent.toFixed(1)}%</p>

      {/* progress bar: the inner bar's width is the percentage */}
      <div className="bar">
        <div className="bar-fill" style={{ width: `${percent}%` }} />
      </div>

      <p className="details">
        {ward.occupied_beds} of {ward.total_beds} beds occupied · {free} free
      </p>

      <div className="update-row">
        <input
          type="number"
          min="0"
          max={ward.total_beds}
          value={value}
          aria-label={`Occupied beds in ${ward.ward_name}`}
          onChange={(e) => setValue(e.target.value)}
        />
        <button onClick={() => onUpdate(ward.id, value)}>Update</button>
        <button
          className="delete"
          onClick={() => onDelete(ward.id, ward.ward_name)}>
            Delete
        </button>
      </div>
    </div>
  )
}