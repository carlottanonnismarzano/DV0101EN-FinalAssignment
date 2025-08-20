import pandas as pd
import numpy as np
import plotly.express as px
from dash import Dash, dcc, html, Input, Output

# -----------------------------------------------
# 🔁 Use this block if you DO NOT have a real CSV
# -----------------------------------------------
df = pd.DataFrame({
    'Date': pd.date_range(start='1/1/1980', periods=500, freq='M'),
    'Recession': [0]*400 + [1]*100,
    'Automobile_Sales': np.random.randint(1000, 5000, 500),
    'GDP': np.random.uniform(20000, 50000, 500),
    'unemployment_rate': np.random.uniform(3, 12, 500),
    'Consumer_Confidence': np.random.uniform(50, 100, 500),
    'Seasonality_Weight': np.random.uniform(0.8, 1.2, 500),
    'Price': np.random.uniform(15000, 40000, 500),
    'Advertising_Expenditure': np.random.uniform(5000, 20000, 500),
    'Vehicle_Type': np.random.choice(['Superminicar', 'Smallfamilycar', 'Mediumfamilycar', 'Executivecar', 'Sports'], 500),
    'Competition': np.random.uniform(0, 1, 500),
    'Month': pd.date_range(start='1/1/1980', periods=500, freq='M').month,
    'Year': pd.date_range(start='1/1/1980', periods=500, freq='M').year
})

# -----------------------------------------------
# 🔁 Uncomment this if you DO HAVE real data
# df = pd.read_csv('automobile_sales.csv')
# -----------------------------------------------

year_list = [i for i in range(1980, 2024)]

app = Dash(__name__)

# App Layout
app.layout = html.Div([
    html.H1(
        "Automobile Sales Statistics Dashboard",
        style={'textAlign': 'center', 'color': '#503D36', 'font-size': '24px'}
    ),

    html.Div([
        html.Label("Select Report Type:"),
        dcc.Dropdown(
            id='dropdown-statistics',
            options=[
                {'label': 'Yearly Statistics', 'value': 'Yearly Statistics'},
                {'label': 'Recession Period Statistics', 'value': 'Recession Period Statistics'}
            ],
            placeholder='Select a report type',
            value='Select Statistics',
            style={'width': '80%', 'padding': '3px', 'fontSize': '20px', 'textAlignLast': 'center'}
        )
    ], style={'width': '48%', 'display': 'inline-block'}),

    html.Div([
        html.Label("Select Year:"),
        dcc.Dropdown(
            id='select-year',
            options=[{'label': str(i), 'value': i} for i in year_list],
            placeholder='Select year',
            value='Select year',
            style={'width': '80%', 'padding': '3px', 'fontSize': '20px', 'textAlignLast': 'center'}
        )
    ], style={'width': '48%', 'display': 'inline-block', 'float': 'right'}),

    html.Div([
        html.Div(id='output-container', className='chart-grid', style={'display': 'flex', 'flexWrap': 'wrap', 'justifyContent': 'space-between'})
    ], style={'marginTop': '40px'})
])

# Enable or disable year dropdown
@app.callback(
    Output('select-year', 'disabled'),
    Input('dropdown-statistics', 'value')
)
def update_input_container(selected_statistics):
    return selected_statistics != 'Yearly Statistics'

# Display graphs
@app.callback(
    Output('output-container', 'children'),
    [Input('dropdown-statistics', 'value'),
     Input('select-year', 'value')]
)
def update_output_container(selected_statistics, selected_year):
    if selected_statistics == 'Recession Period Statistics':
        recession_data = df[df['Recession'] == 1]

        # Plot 1
        yearly_rec = recession_data.groupby('Year')['Automobile_Sales'].mean().reset_index()
        R_chart1 = dcc.Graph(
            figure=px.line(yearly_rec, x='Year', y='Automobile_Sales',
                           title="Average Automobile Sales Over Recession Period (Year-wise)"))

        # Plot 2
        average_sales = recession_data.groupby('Vehicle_Type')['Automobile_Sales'].mean().reset_index()
        R_chart2 = dcc.Graph(
            figure=px.bar(average_sales, x='Vehicle_Type', y='Automobile_Sales',
                          title="Average Vehicles Sold by Vehicle Type During Recession"))

        # Plot 3
        exp_rec = recession_data.groupby('Vehicle_Type')['Advertising_Expenditure'].sum().reset_index()
        R_chart3 = dcc.Graph(
            figure=px.pie(exp_rec, values='Advertising_Expenditure', names='Vehicle_Type',
                          title="Total Advertising Expenditure Share by Vehicle Type During Recession"))

        # Plot 4
        unemp_data = recession_data.groupby(['unemployment_rate', 'Vehicle_Type'])['Automobile_Sales'].mean().reset_index()
        R_chart4 = dcc.Graph(
            figure=px.bar(unemp_data, x='unemployment_rate', y='Automobile_Sales', color='Vehicle_Type',
                          labels={'unemployment_rate': 'Unemployment Rate', 'Automobile_Sales': 'Average Automobile Sales'},
                          title='Effect of Unemployment Rate on Vehicle Type and Sales During Recession'))

        return [
            html.Div(className='chart-item', children=[html.Div(children=R_chart1), html.Div(children=R_chart2)],
                     style={'display': 'flex', 'width': '100%', 'justifyContent': 'space-between'}),
            html.Div(className='chart-item', children=[html.Div(children=R_chart3), html.Div(children=R_chart4)],
                     style={'display': 'flex', 'width': '100%', 'justifyContent': 'space-between'})
        ]

    elif selected_statistics == 'Yearly Statistics' and isinstance(selected_year, int):
        yearly_data = df[df['Year'] == selected_year]

        # Plot 1
        yas = df.groupby('Year')['Automobile_Sales'].mean().reset_index()
        Y_chart1 = dcc.Graph(
            figure=px.line(yas, x='Year', y='Automobile_Sales',
                           title='Average Automobile Sales (1980-2013)'))

        # Plot 2
        mas = yearly_data.groupby('Month')['Automobile_Sales'].sum().reset_index()
        Y_chart2 = dcc.Graph(
            figure=px.line(mas, x='Month', y='Automobile_Sales',
                           title=f'Total Monthly Automobile Sales in Year {selected_year}'))

        # Plot 3
        avr_vdata = yearly_data.groupby('Vehicle_Type')['Automobile_Sales'].mean().reset_index()
        Y_chart3 = dcc.Graph(
            figure=px.bar(avr_vdata, x='Vehicle_Type', y='Automobile_Sales',
                          title=f'Average Vehicles Sold by Vehicle Type in the year {selected_year}'))

        # Plot 4
        exp_data = yearly_data.groupby('Vehicle_Type')['Advertising_Expenditure'].sum().reset_index()
        Y_chart4 = dcc.Graph(
            figure=px.pie(exp_data, values='Advertising_Expenditure', names='Vehicle_Type',
                          title=f'Total Advertisement Expenditure for Each Vehicle in Year {selected_year}'))

        return [
            html.Div(className='chart-item', children=[html.Div(children=Y_chart1), html.Div(children=Y_chart2)],
                     style={'display': 'flex', 'width': '100%', 'justifyContent': 'space-between'}),
            html.Div(className='chart-item', children=[html.Div(children=Y_chart3), html.Div(children=Y_chart4)],
                     style={'display': 'flex', 'width': '100%', 'justifyContent': 'space-between'})
        ]

    else:
        return []

if __name__ == '__main__':
    app.run(debug=True, port=8050)
