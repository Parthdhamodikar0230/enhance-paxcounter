import dash
from dash import html, dcc
from dash.dependencies import Input, Output
import plotly.graph_objs as go

def get_color(state):
    return {
        "LOW": "#2ecc71",        # green
        "MODERATE": "#f1c40f",   # yellow
        "HIGH": "#e67e22",       # orange
        "CRITICAL": "#e74c3c"    # red
    }.get(state, "#95a5a6")


def start_dashboard(shared):

    app = dash.Dash(__name__)
    app.title = "Enhanced PaxCounter"

    app.layout = html.Div(style={
        "fontFamily": "Arial",
        "padding": "20px",
        "backgroundColor": "#f4f6f7"
    }, children=[

        html.H1("Enhanced PaxCounter Dashboard", style={
            "textAlign": "center"
        }),

        # ---------------- STATUS CARD ----------------
        html.Div(id="status-card", style={
            "padding": "30px",
            "borderRadius": "15px",
            "color": "white",
            "textAlign": "center",
            "fontSize": "28px",
            "marginBottom": "20px"
        }),

        # ---------------- METRICS ----------------
        html.Div(style={
            "display": "flex",
            "justifyContent": "space-around",
            "marginBottom": "20px"
        }, children=[

            html.Div(id="score-box", style=card_style()),
            html.Div(id="trend-box", style=card_style()),
            html.Div(id="confidence-box", style=card_style()),
            html.Div(id="devices-box", style=card_style())

        ]),

        # ---------------- ACTION ----------------
        html.Div(id="action-box", style={
            "padding": "20px",
            "borderRadius": "10px",
            "backgroundColor": "#ffffff",
            "fontSize": "18px",
            "textAlign": "center",
            "marginBottom": "20px"
        }),

        # ---------------- GRAPH ----------------
        dcc.Graph(id="graph"),

        dcc.Interval(id="tick", interval=2000)

    ])

    # ---------------- CALLBACK ----------------
    @app.callback(
        [
            Output("status-card", "children"),
            Output("status-card", "style"),

            Output("score-box", "children"),
            Output("trend-box", "children"),
            Output("confidence-box", "children"),
            Output("devices-box", "children"),

            Output("action-box", "children"),
            Output("graph", "figure")
        ],
        Input("tick", "n_intervals")
    )
    def update(_):

        data = shared.copy()

        state = data.get("state", "UNKNOWN")
        color = get_color(state)

        # Status card
        status_style = {
            "padding": "30px",
            "borderRadius": "15px",
            "color": "white",
            "textAlign": "center",
            "fontSize": "32px",
            "marginBottom": "20px",
            "backgroundColor": color
        }

        # Metrics
        score = data.get("presence_score", 0)
        trend = data.get("trend", "N/A")
        confidence = data.get("confidence", "N/A")
        devices = data.get("active_devices", 0)

        # Graph
        fig = go.Figure(go.Scatter(
            y=data.get("history", []),
            mode="lines+markers"
        ))

        fig.update_layout(
            title="Crowd Level Over Time",
            xaxis_title="Time",
            yaxis_title="Presence Score"
        )

        return (
            f"STATUS: {state}",
            status_style,

            metric("Score", score),
            metric("Trend", trend),
            metric("Confidence", confidence),
            metric("Active Devices", devices),

            f"Recommended Action: {data.get('action', 'N/A')}",
            fig
        )

    app.run(debug=False)


# ---------------- HELPER UI ----------------

def card_style():
    return {
        "padding": "20px",
        "borderRadius": "10px",
        "backgroundColor": "#ffffff",
        "width": "20%",
        "textAlign": "center",
        "boxShadow": "2px 2px 10px rgba(0,0,0,0.1)"
    }


def metric(title, value):
    return html.Div([
        html.H4(title),
        html.H2(str(value))
    ])