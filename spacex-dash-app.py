# Import required libraries
import pandas as pd
import dash
from dash import html
from dash import dcc
from dash.dependencies import Input, Output
import plotly.express as px

# Read the airline data into pandas dataframe
spacex_df = pd.read_csv("spacex_launch_dash.csv")
max_payload = spacex_df['Payload Mass (kg)'].max()
min_payload = spacex_df['Payload Mass (kg)'].min()

# Create a dash application
app = dash.Dash(__name__)

# Create an app layout
app.layout = html.Div(children=[html.H1('SpaceX Launch Records Dashboard',
                                        style={'textAlign': 'center', 'color': '#503D36',
                                               'font-size': 40}),
                                dcc.Dropdown(
        id='site-dropdown',
        options=[
            {'label': 'All Sites', 'value': 'ALL'},
            {'label': 'CCAFS LC-40', 'value': 'CCAFS LC-40'},
            {'label': 'VAFB SLC-4E', 'value': 'VAFB SLC-4E'},
            {'label': 'KSC LC-39A', 'value': 'KSC LC-39A'},
            {'label': 'CCAFS SLC-40', 'value': 'CCAFS SLC-40'}
        ],
        value='ALL',  # default value
        placeholder="Select a Launch Site here",
        searchable=True
    ),
                                html.Br(),

                                # TASK 2: Add a pie chart to show the total successful launches count for all sites
                                # If a specific launch site was selected, show the Success vs. Failed counts for the site
                                html.Div(dcc.Graph(id='success-pie-chart')),
                                html.Br(),

                                html.P("Payload range (Kg):"),
                                dcc.RangeSlider(
        id='payload-slider',
        min=int(min_payload),
        max=int(max_payload),
        step=100,
        marks={0: '0',
                       100: '100'},
        value=[int(min_payload), int(max_payload)],
        tooltip={"placement": "bottom", "always_visible": False},
        allowCross=False,
        # style centralized
        updatemode='mouseup'
    ),
    html.Br(),

                                # TASK 4: Add a scatter chart to show the correlation between payload and launch success
                                html.Div(dcc.Graph(id='success-payload-scatter-chart')),html.Br()
                                ])

@app.callback(
    Output('success-pie-chart', 'figure'),
    Input('site-dropdown', 'value')
)
def update_pie_chart(selected_site):
    if selected_site == 'ALL':
        # total successes by launch site
        df = spacex_df.groupby('Launch Site', as_index=False)['class'].sum()
        fig = px.pie(df, names='Launch Site', values='class',
                     title='Total Successful Launches by Site (class=1 counts successes)')
        fig.update_traces(textposition='inside', textinfo='percent+label')
    else:
        # success vs failure for the selected site
        filtered = spacex_df[spacex_df['Launch Site'] == selected_site]
        # Count successes and failures
        counts = filtered['class'].value_counts().rename_axis('class').reset_index(name='count')
        # Map 0/1 to labels
        counts['Outcome'] = counts['class'].map({1: 'Success', 0: 'Failure'})
        fig = px.pie(counts, names='Outcome', values='count',
                     title=f"Success vs Failure for site: {selected_site}")
        fig.update_traces(textposition='inside', textinfo='percent+label')
    return fig


@app.callback(
    Output('success-payload-scatter-chart', 'figure'),
    [Input('site-dropdown', 'value'),
     Input('payload-slider', 'value')]
)
def update_scatter_chart(selected_site, payload_range):
    low, high = payload_range
    # filter by payload range
    mask = (spacex_df['Payload Mass (kg)'] >= low) & (spacex_df['Payload Mass (kg)'] <= high)
    filtered_df = spacex_df[mask].copy()

    if selected_site != 'ALL':
        filtered_df = filtered_df[filtered_df['Launch Site'] == selected_site]

    # If empty, create an empty figure with a helpful annotation
    if filtered_df.empty:
        fig = px.scatter(title="No data for the selected filters")
        fig.add_annotation(text="No launch records found for the chosen site & payload range.",
                           xref="paper", yref="paper", x=0.5, y=0.5, showarrow=False,
                           font=dict(size=14))
        return fig

    # scatter: payload vs class, color by booster
    fig = px.scatter(filtered_df,
                 x='Payload Mass (kg)',
                 y='class',
                 color='Booster Version Category',
                 hover_data=['Launch Site', 'Flight Number'] if 'Flight Number' in filtered_df.columns else ['Launch Site'],
                 title=('Correlation between Payload and Success (1=Success, 0=Failure)'
                        + (f" — {selected_site}" if selected_site != 'ALL' else " — All Sites"))
                 )

    # make y-axis display class labels more clearly (0,1)
   
    fig.update_yaxes(
        tickmode='array',
        tickvals=[0, 1],
        ticktext=['Failure (0)', 'Success (1)']
    )
    fig.update_layout(
        legend_title_text='Booster Version Category',
        height=600
    )

    return fig

    


# Run the app
if __name__ == '__main__':
    app.run(port=8053)