# Hospital Bed Availability Tracker
 
**Assignment ID:** 108
**Candidate Name:** **Sarnadip Saha**
**Roll No:** **33671025031**
 
A high-contrast web dashboard that tracks hospital bed occupancy across wards.
Each ward shows its occupancy percentage, and a ward is highlighted in **red**
(and marked CRITICAL) when its occupancy is **above 90%**.
 
## Tech Stack
 
- Backend: Python 3.10+, Flask
- Database: SQLite (`app.db`)
- Frontend: React (Vite)
- Testing: pytest (unit tests), Bruno (manual API testing)
 
## Project Structure
 
```
bed-tracker/
├── app.py              # Flask API (all endpoints, validation, logging)
├── database.py         # Database connection and table creation
├── app.db              # SQLite database with sample wards
├── requirements.txt    # Python dependencies
├── README.md
├── tests/
│   └── test_api.py     # Unit tests for the API
└── frontend/           # React app
    ├── vite.config.js  # Forwards /api requests to Flask
    └── src/
        ├── App.jsx           # Page, API calls, summary bar
        ├── WardCard.jsx      # One ward card (percentage, red highlight)
        ├── AddWardForm.jsx   # Form to add a new ward
        └── index.css         # Styles
```
 
## Database
 
A single table named `beds`:
 
| Column | Type | Notes |
|---|---|---|
| id | INTEGER | Primary key, auto-increment |
| ward_name | TEXT | Required, unique |
| total_beds | INTEGER | Required, must be greater than 0 |
| occupied_beds | INTEGER | Required, between 0 and total_beds |
 
The rules above are enforced by database `CHECK` constraints as well as by the API.
 
## Setup and Run
 
You need Python 3.10+ and Node.js (v18+).
 
### 1. Backend
 
```
python -m venv venv
venv\Scripts\activate          (Mac/Linux: source venv/bin/activate)
pip install -r requirements.txt
python app.py
```
 
The API runs at http://127.0.0.1:5000
 
### 2. Frontend (open a second terminal)
 
```
cd frontend
npm install
npm run dev
```
 
Open the address shown in the terminal, usually http://localhost:5173
 
Keep both terminals running. The frontend forwards all `/api` requests to the
backend, so the backend must be running first.
 
### 3. Run the tests
 
From the project root (not the `frontend` folder):
 
```
python -m pytest
```
 
All 8 tests should pass. Tests use a temporary database, so `app.db` is never changed.
 
## API Endpoints
 
| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/beds` | List all wards with their bed counts |
| POST | `/api/update-bed-status` | Set the occupied beds of a ward |
| POST | `/api/beds` | Add a new ward (extra) |
| DELETE | `/api/beds/<id>` | Delete a ward (extra) |
 
### GET /api/beds
 
Response `200`:
 
```json
[{"id": 1, "ward_name": "ICU", "total_beds": 20, "occupied_beds": 19}]
```
 
### POST /api/update-bed-status
 
Request body:
 
```json
{"id": 1, "occupied_beds": 15}
```
 
Response `200`: `{"message": "Updated"}`
 
### POST /api/beds
 
Request body (`occupied_beds` is optional and defaults to 0):
 
```json
{"ward_name": "Cardiology", "total_beds": 40, "occupied_beds": 12}
```
 
Response `201`: `{"id": 6}`
 
### DELETE /api/beds/<id>
 
Response `200`: `{"message": "Deleted"}`
 
### Status codes
 
| Code | Meaning |
|---|---|
| 200 | Success |
| 201 | Ward created |
| 400 | Invalid input (missing field, wrong type, or bed counts out of range) |
| 404 | Ward not found |
| 409 | A ward with that name already exists |
 
## Business Logic
 
Occupancy % = `occupied_beds / total_beds * 100`, calculated on the frontend
for each ward. If it is above 90%, the card turns red and shows a CRITICAL badge.
A summary bar at the top shows the number of wards and how many are critical.
 
## Assumptions
 
- Ward names are unique.
- `occupied_beds` in the update endpoint is the **new total** number of occupied
  beds (not an increase or decrease amount). The user can raise or lower it.
- The assignment had no way to create wards, so `POST /api/beds` was added to
  create the sample records through the application.
- Exactly 90% occupancy is not red, because the rule says "exceeds 90%".
 
## Enhancements Beyond the Requirements
 
- **Add ward form** on the dashboard, so wards can be created without an API tool.
- **Delete ward** with an "are you sure?" confirmation.
- **Input validation** in the frontend and again in the backend, plus database
  `CHECK` constraints, so invalid data is rejected even if the page is bypassed.
- **SQL injection protection:** all queries use parameters (`?`), never string
  concatenation.
- **Logging** of added wards, updates, deletes and failed requests.
- **Unit tests** (pytest) covering success and error cases for every endpoint.
- **UI/UX:** summary bar, progress bars, high-contrast colours, text labels
  (not colour alone), keyboard focus outlines, and a responsive grid that
  works on small screens.
- Debug mode is turned off (`debug=False`) for safety.
 
## Possible Future Improvements
 
- User login with different roles (nurse and administrator).
- Automatic refresh so the dashboard updates without reloading.
- Occupancy history and charts.
- Pagination and search for hospitals with many wards.
 