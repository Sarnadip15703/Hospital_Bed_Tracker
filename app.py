import logging                              # writes notes about what happens
import sqlite3
from flask import Flask, jsonify, request
from database import get_connection, init_db

# every note shows the time, its importance and a message
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger(__name__)

app = Flask(__name__)   # create our application
init_db()               # make the table if it doesn't exist


# API 1: SHOW all wards (GET only reads data)
@app.get("/api/beds")
def get_beds():
    conn = get_connection()                             # open the database
    rows = conn.execute("SELECT * FROM beds").fetchall()  # read every row
    conn.close()                                        # close the database
    return jsonify([dict(row) for row in rows])         # send rows as JSON


# API 2: ADD a new ward (POST sends data)
@app.post("/api/beds")
def add_ward():
    data = request.get_json(silent=True)   # read what Bruno sent
    if not isinstance(data, dict):         # nothing usable was sent
        return jsonify(error="Send a JSON object"), 400

    # take out each value
    name = data.get("ward_name")
    total = data.get("total_beds")
    occupied = data.get("occupied_beds", 0)   # 0 if not given

    # check the values are sensible
    if not isinstance(name, str) or not name.strip():
        return jsonify(error="ward_name is required"), 400
    if type(total) is not int or type(occupied) is not int:
        return jsonify(error="Bed counts must be whole numbers"), 400
    if total <= 0 or occupied < 0 or occupied > total:
        return jsonify(error="Invalid bed counts"), 400

    # save into the database
    conn = get_connection()
    try:
        cur = conn.execute(
            "INSERT INTO beds (ward_name, total_beds, occupied_beds) VALUES (?, ?, ?)",
            (name.strip(), total, occupied),   # these fill the ? marks
        )
        conn.commit()                          # save permanently
          # in add_ward(), just after conn.commit():
        logger.info("Ward added: %s", name.strip())
        return jsonify(id=cur.lastrowid), 201  # 201 means "created"
    except sqlite3.IntegrityError:             # same ward name again
        return jsonify(error="Ward already exists"), 409
    finally:
        conn.close()                           # always close
# API 3: UPDATE occupied beds of one ward
@app.post("/api/update-bed-status")
def update_bed_status():
    data = request.get_json(silent=True)    # read what Bruno sent
    if not isinstance(data, dict):
        return jsonify(error="Send a JSON object"), 400

    ward_id = data.get("id")                # which ward?
    occupied = data.get("occupied_beds")    # new number of patients

    # both must be whole numbers
    if type(ward_id) is not int or type(occupied) is not int:
        return jsonify(error="id and occupied_beds must be whole numbers"), 400

    conn = get_connection()
    try:
        # find the ward first
        ward = conn.execute(
            "SELECT total_beds FROM beds WHERE id = ?", (ward_id,)
        ).fetchone()

        if ward is None:                    # no ward has this id
            # in update_bed_status(), inside "if ward is None:" before the return:
            logger.warning("Update failed: ward %s not found", ward_id)
            
            return jsonify(error="Ward not found"), 404

        # patients can't be negative or more than the beds
        if occupied < 0 or occupied > ward["total_beds"]:
            return jsonify(error="occupied_beds is out of range"), 400

        conn.execute(
            "UPDATE beds SET occupied_beds = ? WHERE id = ?",
            (occupied, ward_id),
        )
        conn.commit()                       # save the change
    # in update_bed_status(), just after conn.commit():
        logger.info("Ward %s occupancy set to %s", ward_id, occupied)
        return jsonify(message="Updated"), 200
    finally:
        conn.close()
# API 4: DELETE one ward (the id is part of the URL, e.g. /api/beds/3)
@app.delete("/api/beds/<int:ward_id>")
def delete_ward(ward_id):
    conn = get_connection()
    try:
        cur = conn.execute("DELETE FROM beds WHERE id = ?", (ward_id,))
        conn.commit()

        if cur.rowcount == 0:        # 0 rows deleted = no ward had this id
            logger.warning("Delete failed: ward %s not found", ward_id)
            return jsonify(error="Ward not found"), 404

        logger.info("Ward %s deleted", ward_id)
        return jsonify(message="Deleted"), 200
    finally:
        conn.close()                 # always close the database

# start the server
if __name__ == "__main__":
    app.run(debug=False)  