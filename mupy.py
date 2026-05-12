import dash
from dash import dcc, html, Input, Output, State
import dash_bootstrap_components as dbc
import plotly.graph_objects as go
import magpylib as magpy
import numpy as np

app = dash.Dash(__name__, external_stylesheets=[dbc.themes.BOOTSTRAP])

# ---------- Layout ----------
app.layout = dbc.Container([
    html.H2("🧲 MagFieldLab - 磁体模拟平台 MVP"),
    dbc.Row([
        dbc.Col([
            html.Label("磁体类型"),
            dcc.Dropdown(
                id='magnet-type',
                options=[
                    {'label': 'Cylinder', 'value': 'Cylinder'},
                    {'label': 'Box', 'value': 'Box'},
                    {'label': 'Sphere', 'value': 'Sphere'}
                ],
                value='Cylinder'
            ),
            html.Div(id='dimension-inputs'),
            html.Label("磁化方向 (X, Y, Z)"),
            dbc.InputGroup([
                dbc.Input(id='mag-x', type='number', placeholder='X', value=0),
                dbc.Input(id='mag-y', type='number', placeholder='Y', value=0),
                dbc.Input(id='mag-z', type='number', placeholder='Z', value=1000),
            ]),
            html.Br(),
            dbc.Button("生成磁体与磁场线", id='generate-btn', color='primary')
        ], width=4),
        dbc.Col([
            dcc.Graph(id='magnet-plot', style={'height': '600px'})
        ], width=8)
    ])
], fluid=True)

# ---------- Callbacks ----------
@app.callback(
    Output('dimension-inputs', 'children'),
    Input('magnet-type', 'value')
)
def update_dimension_inputs(mag_type):
    if mag_type == 'Cylinder':
        return html.Div([
            html.Label("半径"),
            dbc.Input(id='radius', type='number', value=2),
            html.Label("高度"),
            dbc.Input(id='height', type='number', value=6)
        ])
    elif mag_type == 'Box':
        return html.Div([
            html.Label("尺寸 (x, y, z)"),
            dbc.InputGroup([
                dbc.Input(id='size-x', type='number', value=4),
                dbc.Input(id='size-y', type='number', value=4),
                dbc.Input(id='size-z', type='number', value=4),
            ])
        ])
    elif mag_type == 'Sphere':
        return html.Div([
            html.Label("半径"),
            dbc.Input(id='radius', type='number', value=3)
        ])

@app.callback(
    Output('magnet-plot', 'figure'),
    Input('generate-btn', 'n_clicks'),
    State('magnet-type', 'value'),
    State('radius', 'value'),
    State('height', 'value'),
    State('size-x', 'value'),
    State('size-y', 'value'),
    State('size-z', 'value'),
    State('mag-x', 'value'),
    State('mag-y', 'value'),
    State('mag-z', 'value')
)
def generate_magnet_plot(n, mag_type, radius, height, sx, sy, sz, mx, my, mz):
    if not n:
        return go.Figure()

    # Create magnet
    magnet = None
    if mag_type == 'Cylinder':
        magnet = magpy.magnet.Cylinder(magnetization=(mx, my, mz), dimension=(radius, height))
    elif mag_type == 'Box':
        magnet = magpy.magnet.Box(magnetization=(mx, my, mz), dimension=(sx, sy, sz))
    elif mag_type == 'Sphere':
        magnet = magpy.magnet.Sphere(magnetization=(mx, my, mz), diameter=2*radius)

    # Create field line
    start = np.array([[0, 0, 10]])
    path = magpy.get_field_path(magnet, start, observers=50)

    # Plot
    fig = go.Figure()
    fig.add_trace(magnet.show(return_fig=True).data[0])  # Magnet shape
    fig.add_trace(go.Scatter3d(
        x=path[:,0], y=path[:,1], z=path[:,2],
        mode='lines',
        line=dict(color='blue', width=4),
        name='磁场线'
    ))
    fig.update_layout(scene=dict(aspectmode='data'), margin=dict(t=0, l=0, r=0, b=0))
    return fig

if __name__ == '__main__':
    app.run(debug=True)
