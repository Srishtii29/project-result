from flask import Flask, render_template, request, url_for
import sqlite3
import os

app = Flask(__name__)

# Helper function to query the database
def query_db(query, params=()):
    # Ensure we point to the correct database location
    db_path = os.path.join(os.path.dirname(__file__), 'output_data.db')
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute(query, params)
    results = cursor.fetchall()
    conn.close()
    return results

@app.route('/', methods=['GET', 'POST'])
def index():
    results = []
    error = None
    if request.method == 'POST':
        search_query = request.form.get('student_name', '').strip()
        if search_query:
            # This SQL finds the student AND calculates their rank based on CGPA
            sql = """
                SELECT *,
                (SELECT COUNT(*) FROM all_students WHERE CAST(CGPA AS FLOAT) > CAST(s.CGPA AS FLOAT)) + 1 AS overall_rank
                FROM all_students s
                WHERE UPPER(Name) LIKE UPPER(?)
                OR UPPER(Roll_No) LIKE UPPER(?)
                ORDER BY CAST(SGPA AS FLOAT) DESC
            """
            term = f"%{search_query}%"
            results = query_db(sql, (term, term))

            if not results:
                error = f"No results found for '{search_query}'"

    return render_template('index.html', results=results, error=error, is_ranking=False)

@app.route('/rankings')
def rankings():
    category = request.args.get('category', 'overall')
    value = request.args.get('value', '').strip()

    conn = sqlite3.connect('output_data.db')
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    # Base Query
    sql = "SELECT * FROM all_students"
    params = []

    # Filtering and Sorting Logic
    if category == 'overall_cgpa':
        # Primary sort is CGPA, secondary (tie-breaker) is SGPA
        sql += " ORDER BY CAST(CGPA AS FLOAT) DESC, CAST(SGPA AS FLOAT) DESC"

    elif category == 'section' and value:
        sql += " WHERE Roll_No LIKE ?"
        params.append(f"25{value}%")
        sql += " ORDER BY CAST(SGPA AS FLOAT) DESC"

    elif category == 'branch' and value:
        sql += " WHERE Program LIKE ?"
        params.append(f"%{value}%")
        sql += " ORDER BY CAST(SGPA AS FLOAT) DESC"

    else:
        # Default Overall SGPA Rank
        sql += " ORDER BY CAST(SGPA AS FLOAT) DESC"

    cursor.execute(sql, params)
    results = cursor.fetchall()
    conn.close()

    return render_template('index.html', results=results, is_ranking=True, category=category)

if __name__ == '__main__':
    # Use port 5000 for Codespaces compatibility
    app.run(debug=True, port=5000)
