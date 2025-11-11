from flask import Flask, render_template, request
from oper import *
from datetime import datetime

app = Flask(__name__)


stats_data = None
start = None
end = None

@app.route("/", methods=["GET", "POST"])
def index():
    global start, end, stats_data

    if request.method == "POST":
        srudb_path = request.form["srudb"]

        # Load in-memory data from SRUDB
        mapping_data = Sruconvert_table_to_data(srudb_path, 'SruDbIdMapTable')
        stats_data = convert_table_to_data(srudb_path, '{973F5D5C-1D90-4944-BE8E-24B94231A174}')

        # Get and parse input date range
        start = request.form["startdate"]
        end = request.form["enddate"]
        start_datetime = datetime.strptime(start, "%Y-%m-%dT%H:%M")
        end_datetime = datetime.strptime(end, "%Y-%m-%dT%H:%M")

        # Format for display
        start_formatted = start_datetime.strftime("%Y-%m-%d %H:%M")
        end_formatted = end_datetime.strftime("%Y-%m-%d %H:%M")

        # Convert to OLE timestamp format
        startt = string_to_ole_timestamp(start)
        endt = string_to_ole_timestamp(end)

        # Summarize usage
        netusage, summary_rows = summarize_app_usage_from_data(stats_data, mapping_data, startt, endt)

        # Prepare for HTML table
        headers = list(summary_rows[0].keys()) if summary_rows else []
        data = [list(row.values()) for row in summary_rows]

        return render_template(
            'table.html',
            headers=headers,
            data=data,
            startdate=start_formatted,
            enddate=end_formatted,
            netusage=netusage,
            datetime=datetime
        )

    return render_template("index.html")


@app.route("/details", methods=["GET", "POST"])
def byapp():
    global start, end, stats_data

    sid = request.args.get('sid')
    dur = request.args.get('dur')

    if not sid or not dur or stats_data is None:
        return "Missing required data or state. Please submit the form first.", 400

    # Generate graph data
    gr = genGraph(start, end, int(dur), int(sid), stats_data)

    return render_template('graph.html', cat=gr[0], data=gr[1], sid=sid)


if __name__ == "__main__":
    app.run(debug=True)
