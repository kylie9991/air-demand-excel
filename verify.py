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
