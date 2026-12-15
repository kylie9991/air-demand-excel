"""Independent check of all forecasts and error metrics. Does not edit the workbook."""
import csv
from pathlib import Path
from math import isclose
from openpyxl import load_workbook
root=Path(__file__).parent
book=load_workbook(root/'Demand.xlsx',data_only=True)
records=list(csv.DictReader((root/'flights.csv').open()))
assert len(records)==144
series=[int(a['passengers']) for a in records]
assert series==[c.value for row in book['История']['C6:N17'] for c in row]
errors=[0.,0.]
for i in range(84,144):
    start=i//12*12
    trend=sum(series[start-12:start])/sum(series[start-24:start-12])
    for j,pred in enumerate([series[i-12],series[i-12]*trend]):
        assert isclose(pred,book['Прогноз'].cell(i-78,[5,7][j]).value)
        errors[j]+=abs(pred-series[i])
for j,col in enumerate('FG'):
    wape=errors[j]/sum(series[84:])
    assert isclose(wape,book['Обзор'][col+'11'].value)
    print(col,f'{wape:.3%}')

plan = book['План-факт']
year, weight, tolerance = [plan[a].value for a in ('B6','C6','D6')]
start = (year - 1949) * 12
growth = sum(series[start-12:start]) / sum(series[start-24:start-12]) - 1
deltas, states = [], []
for month in range(12):
    estimate = series[start-12+month] * (1 + weight*growth)
    delta = series[start+month] - estimate
    ratio = delta / estimate
    state = 'В допуске' if abs(ratio) <= tolerance else ('Выше плана' if ratio > 0 else 'Ниже плана')
    states.append(state)
    deltas.append(delta)
    assert isclose(plan.cell(month+10,4).value, estimate)
    assert plan.cell(month+10,9).value == state
actual = sum(series[start:start+12])
assert isclose(plan['E6'].value, sum(map(abs,deltas))/actual)
assert isclose(plan['I6'].value, sum(deltas)/actual, abs_tol=1e-10)
for col in 'FGH':
    assert plan[col+'6'].value == states.count(plan[col+'5'].value)
print(year, plan['E6'].value, states)
