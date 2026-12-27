# %%
import pandas as pd
import datetime
import time
import numpy as np

from yahooquery import Ticker

# %%
pd.set_option('display.max_rows', None)

# %%
symbol = 'AAPL'
stock = Ticker(symbol)

# %%
### Simple forecast of future FCF based on previous FCF growth ratio
### Get Historic FCF
df_cash = pd.DataFrame(stock.cash_flow())
df_cash['asOfDate'] = pd.to_datetime(df_cash['asOfDate'])
df_cash.set_index('asOfDate', inplace=True)
cash_period = df_cash['periodType'].iloc[0]
df_cash = df_cash.iloc[:, 2:]
df_cash['FreeCashFlow']

# %%
### Get Historic Net Debt
df_balance = pd.DataFrame(stock.balance_sheet())
df_balance['asOfDate'] = pd.to_datetime(df_balance['asOfDate'])
df_balance.set_index('asOfDate', inplace=True)

df_balance = df_balance.iloc[:, 2:]
df_balance

# %%
net_debt = df_balance['NetDebt'].iloc[-1]
net_debt

# %%
### Create a convert to list function for future wrangling
def column_to_list(df, column_name):
    data_list = df[column_name].tolist()
    data_list = [x for x in data_list if pd.notnull(x)]
    return data_list

# %%
historic_fcf = column_to_list(df_cash, 'FreeCashFlow')
historic_fcf

# %%
### calculate avg growth rate of FCF for simple forecasting
fcf_avg_growth_rate = np.mean([(historic_fcf[i]-historic_fcf[i-1])/historic_fcf[i-1] for i in range(1, len(historic_fcf))])
fcf_avg_growth_rate

# %%
### future projections for next 5 years
future_year = 5
future_fcf = [historic_fcf[-1] * (1 + fcf_avg_growth_rate) ** (i + 1) for i in range(future_year)]
future_fcf

# %%
import matplotlib.pyplot as plt
historical_years = [2021, 2022, 2023, 2024, 2025, 2026]

forecast_years = [2027, 2028, 2029, 2030, 2031]

#plot by combining data
all_years = historical_years + forecast_years
all_fcf = historic_fcf + future_fcf

#plot creation
plt.figure(figsize=(12,6))

#historic data plotted
plt.plot(historical_years, historic_fcf, marker='o', linestyle='-', color='blue', label='Historical FCF')

#forecast data plotted
plt.plot(forecast_years, future_fcf, marker='o', linestyle='--', color='red', label='Forecast FCF')

#separate both datas with a line
plt.axvline(x=historical_years[-1], color='grey', linestyle=':', label='Current Year')

#plot customization
plt.title('Free Cash Flow: Historical vs Forecast', fontsize=16)
plt.xlabel('Year', fontsize=12)
plt.ylabel('Free Cash Flow (in Millions)', fontsize=12)
plt.grid(True, linestyle='--', alpha=0.7)
plt.legend()

#adjust y-axis to start from 0
plt.ylim(bottom=0)

#data labels added
for i, value in enumerate(all_fcf):
    plt.text(all_years[i], value, f'{value}', ha='center', va='bottom')

#display plot
plt.tight_layout()
plt.show()

# %%
### number of shares outstanding
import requests
from bs4 import BeautifulSoup

company = 'apple'

url = f"https://companiesmarketcap.com/{company}/shares-outstanding/"
response = requests.get(url)
response

#parse html
soup = BeautifulSoup(response.content, 'html.parser')

shares_outstanding_element = soup.find('span', class_='background-ya')
shares_outstanding = shares_outstanding_element.text.strip() if shares_outstanding_element else "Not Found"
shares_outstanding

# %%
def string_to_number(s):
    try:
        return int(s.replace(',',''))
    except ValueError:
        try:
            return float(s.replace(',',''))
        except ValueError:
            print(f"Error: Unable to convert {s} to a number.")
            return None
shares_outstanding_num = string_to_number(shares_outstanding)
shares_outstanding_num

# %%
### get wacc
import requests
from bs4 import BeautifulSoup

#send get request to webpage
url = f"https://valueinvesting.io/{symbol}/valuation/wacc"
response = requests.get(url)
wacc = ''

#parse html
soup = BeautifulSoup(response.content, 'html.parser')

#find element containing wacc value, in td with class "align_right orange"
wacc_element = soup.find('td', class_='align_right orange')

if wacc_element:
    wacc = wacc_element.text_strip()
    print(f"WACC for Apple (AAPL): {wacc}")
else:
    print("WACC value not found on the page.")

#if needed, convert wacc to a float
if wacc:
    wacc_float = float(wacc.rstrip('%'))
    print(f"WACC as a float: {wacc_float}%")

# %%
### DCF Function
def present_value(fcf, wacc):
    return [fcf[i]/(1+wacc)**(i+1) for i in range(len(fcf))]
#calculate PV
pv = present_value(fcf = future_fcf, wacc = 0.088)
pv

# %%
def DCF(fcf, wacc, terminal_growth_rate, net_debt, num_shares_outstanding = shares_outstanding):
    pv_fcf = present_value(fcf, wacc)

    #calculate TV
    terminal_value = (fcf[-1] * (1+terminal_growth_rate))/(wacc - terminal_growth_rate)

    #calculate PV TV
    pv_terminal_value = terminal_value/(1+wacc)**len(fcf)

    #calculate EV
    enterprise_value = sum(pv_fcf) + pv_terminal_value

    #calculate equity value
    equity_value = enterprise_value - net_debt

    #calculate intrinsic stock price
    intrinsic_stock_price = equity_value/num_shares_outstanding

    return print(f"Intrinsic Stock Price is: ${intrinsic_stock_price:.2f}")

# %%
DCF(fcf=future_fcf, wacc=0.088, terminal_growth_rate=0.03, net_debt=net_debt, num_shares_outstanding=shares_outstanding_num)


