"""
Savanna Fresh Foods: Real-Time Cold-Chain Intelligence
Simulated prototype for BIT 2401 CAT 2.

Run:
    python demo.py
Then open dashboard.html in your browser.

This is a simulation, not a connection to physical sensors or a live lakehouse.
"""
from datetime import datetime, timedelta
from html import escape
import json
from pathlib import Path

THRESHOLD_C = 5.0
DURATION_MINUTES = 10
ROOMS = ["B01", "B02", "B03", "B04", "B05"]
TOTAL_MINUTES = 120


def make_readings():
    """Create two hours of one-minute readings for five simulated rooms."""
    start = datetime(2026, 12, 1, 8, 0, 0)
    readings = []
    for minute in range(TOTAL_MINUTES):
        for room_index, room in enumerate(ROOMS):
            temperature = 3.5 + (room_index * 0.15)
            # Faults begin at minute 30 and 80; alerts should fire at 40 and 90.
            if room == "B02" and minute >= 30:
                temperature = 7.2
            if room == "B04" and minute >= 80:
                temperature = 6.8
            readings.append({
                "room": room,
                "minute": minute,
                "timestamp": (start + timedelta(minutes=minute)).isoformat(timespec="minutes"),
                "temperature": round(temperature, 1)
            })
    return readings


def detect_alerts(readings, threshold=THRESHOLD_C, duration=DURATION_MINUTES):
    """
    Raise one alert after a room remains above threshold for duration minutes.
    Duplicate/out-of-order readings are ignored. A gap resets the active episode.
    """
    latest_minute = {}
    state = {}
    alerts = []

    for item in readings:
        room = item["room"]
        minute = item["minute"]

        # Ignore duplicate or older readings for this room.
        if room in latest_minute and minute <= latest_minute[room]:
            continue

        previous = latest_minute.get(room)
        if previous is not None and minute != previous + 1:
            state[room] = {"start": None, "alerted": False}

        latest_minute[room] = minute
        room_state = state.setdefault(room, {"start": None, "alerted": False})

        if item["temperature"] > threshold:
            if room_state["start"] is None:
                room_state["start"] = minute
                room_state["alerted"] = False

            if (not room_state["alerted"]
                    and minute - room_state["start"] >= duration):
                alerts.append({
                    "room": room,
                    "minute": minute,
                    "timestamp": item["timestamp"],
                    "temperature": item["temperature"],
                    "message": (
                        f"{room}: temperature remained above "
                        f"{threshold:.1f} °C for {duration} minutes."
                    )
                })
                room_state["alerted"] = True
        else:
            state[room] = {"start": None, "alerted": False}

    return alerts


def build_dashboard(readings, alerts):
    latest = {}
    for row in readings:
        latest[row["room"]] = row

    room_cards = []
    for room in ROOMS:
        row = latest[room]
        is_alert = any(a["room"] == room for a in alerts)
        status = "ALERT" if is_alert else "NORMAL"
        css = "alert" if is_alert else "normal"
        room_cards.append(f"""
        <article class="room {css}">
          <div class="room-head"><strong>{escape(room)}</strong><span>{status}</span></div>
          <div class="temp">{row['temperature']:.1f}<small> °C</small></div>
          <p>Latest simulated reading · minute {row['minute']}</p>
        </article>""")

    alert_rows = []
    for a in alerts:
        alert_rows.append(
            "<tr><td>{}</td><td>Minute {}</td><td>{:.1f} °C</td><td>{}</td></tr>".format(
                escape(a["room"]), a["minute"], a["temperature"], escape(a["message"])
            )
        )
    if not alert_rows:
        alert_rows.append('<tr><td colspan="4">No alerts generated.</td></tr>')

    # SVG temperature trend: one line per room, with the two fault rooms emphasized.
    colors = {"B01": "#64748b", "B02": "#dc2626", "B03": "#0d9488",
              "B04": "#d97706", "B05": "#7c3aed"}
    points_by_room = {r: [] for r in ROOMS}
    for row in readings:
        points_by_room[row["room"]].append(row)
    chart_lines = []
    for room, rows in points_by_room.items():
        sampled = rows[::5]
        coords = []
        for row in sampled:
            x = 55 + (row["minute"] / 119) * 690
            y = 220 - ((row["temperature"] - 2) / 6) * 175
            coords.append(f"{x:.1f},{y:.1f}")
        chart_lines.append(
            f'<polyline fill="none" stroke="{colors[room]}" stroke-width="3" '
            f'points="{" ".join(coords)}"/>'
        )
    legend = " ".join(
        f'<span><i style="background:{colors[r]}"></i>{r}</span>' for r in ROOMS
    )

    page = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Savanna Fresh | Cold-Chain Intelligence</title>
<style>
:root{{--ink:#172033;--muted:#64748b;--line:#e2e8f0;--bg:#f5f7fb}}
*{{box-sizing:border-box}}body{{margin:0;background:var(--bg);color:var(--ink);font:15px Arial,sans-serif}}
header{{background:#123b55;color:white;padding:26px max(22px,calc((100% - 1120px)/2))}}
header h1{{margin:0 0 7px;font-size:25px}}header p{{margin:0;color:#d7e7ef}}
main{{max-width:1120px;margin:24px auto;padding:0 18px}}
.notice{{background:#fff7ed;border:1px solid #fed7aa;color:#9a3412;padding:12px 15px;border-radius:10px;margin-bottom:18px}}
.kpis{{display:grid;grid-template-columns:repeat(3,1fr);gap:14px;margin-bottom:18px}}
.card,.room,.panel{{background:white;border:1px solid var(--line);border-radius:12px;padding:17px}}
.kpi-label{{color:var(--muted);font-size:13px}}.kpi-value{{font-size:28px;font-weight:700;margin-top:8px}}
.rooms{{display:grid;grid-template-columns:repeat(5,1fr);gap:12px;margin:14px 0 20px}}
.room-head{{display:flex;justify-content:space-between;gap:5px;font-size:14px}}
.room-head span{{font-size:10px;font-weight:bold;letter-spacing:.5px}}
.normal .room-head span{{color:#15803d}}.alert .room-head span{{color:#b91c1c}}
.temp{{font-size:28px;font-weight:700;margin:15px 0 5px}}.room p{{font-size:11px;color:var(--muted);margin:0}}
.alert{{border-color:#fca5a5;background:#fffafa}}
h2{{font-size:18px;margin:0 0 14px}}.panel{{margin-bottom:18px;overflow:hidden}}
svg{{width:100%;height:auto;display:block}}.legend{{display:flex;gap:15px;flex-wrap:wrap;color:var(--muted);font-size:12px;margin-top:8px}}
.legend i{{display:inline-block;width:10px;height:10px;border-radius:50%;margin-right:5px}}
table{{width:100%;border-collapse:collapse;font-size:13px}}th,td{{padding:11px 8px;text-align:left;border-bottom:1px solid var(--line)}}th{{color:var(--muted)}}
footer{{color:var(--muted);font-size:12px;padding:8px 0 28px}}
@media(max-width:750px){{.rooms{{grid-template-columns:repeat(2,1fr)}}.kpis{{grid-template-columns:1fr}}}}
</style></head>
<body>
<header><h1>Savanna Fresh Foods</h1><p>Real-Time Cold-Chain Intelligence · Simulated prototype</p></header>
<main>
<div class="notice"><strong>Demonstration notice:</strong> These are simulated readings, not live sensor data. The 5 °C threshold is an assumption requiring product-specific validation.</div>
<section class="kpis">
<div class="card"><div class="kpi-label">Cold rooms monitored</div><div class="kpi-value">5</div></div>
<div class="card"><div class="kpi-label">Simulated monitoring period</div><div class="kpi-value">2 hours</div></div>
<div class="card"><div class="kpi-label">Temperature alerts generated</div><div class="kpi-value">{len(alerts)}</div></div>
</section>
<h2>Cold-room status</h2>
<section class="rooms">{''.join(room_cards)}</section>
<section class="panel">
<h2>Temperature trend (sampled every 5 minutes)</h2>
<svg viewBox="0 0 780 260" role="img" aria-label="Temperature trend chart">
<line x1="55" y1="45" x2="745" y2="45" stroke="#e2e8f0"/>
<line x1="55" y1="132" x2="745" y2="132" stroke="#e2e8f0"/>
<line x1="55" y1="220" x2="745" y2="220" stroke="#94a3b8"/>
<line x1="55" y1="132" x2="745" y2="132" stroke="#dc2626" stroke-dasharray="6 5"/>
<text x="8" y="49" font-size="12" fill="#64748b">8 °C</text>
<text x="8" y="136" font-size="12" fill="#dc2626">5 °C</text>
<text x="8" y="224" font-size="12" fill="#64748b">2 °C</text>
<text x="55" y="245" font-size="11" fill="#64748b">0 min</text>
<text x="390" y="245" font-size="11" fill="#64748b">60 min</text>
<text x="710" y="245" font-size="11" fill="#64748b">120 min</text>
{''.join(chart_lines)}
</svg><div class="legend">{legend}</div>
</section>
<section class="panel"><h2>Generated alerts</h2>
<table><thead><tr><th>Room</th><th>Alert time</th><th>Temperature</th><th>Event</th></tr></thead>
<tbody>{''.join(alert_rows)}</tbody></table>
</section>
<footer>BIT 2401 Advanced Business Intelligence · Individual Capstone demonstration ·
Prototype only: physical sensors, message broker, phone notifications and live lakehouse integration are not implemented.</footer>
</main></body></html>"""
    Path("dashboard.html").write_text(page, encoding="utf-8")


def main():
    readings = make_readings()
    alerts = detect_alerts(readings)
    build_dashboard(readings, alerts)

    print("Savanna Fresh cold-chain simulation completed.")
    print(f"Rooms monitored: {len(ROOMS)}")
    print(f"Readings generated: {len(readings)}")
    print(f"Monitoring period: {TOTAL_MINUTES} simulated minutes")
    print(f"Alerts generated: {len(alerts)}")
    for alert in alerts:
        print(f"  Minute {alert['minute']}: {alert['message']}")
    print("Dashboard created: dashboard.html")
    print("Open dashboard.html in your web browser to view the results.")


if __name__ == "__main__":
    main()
