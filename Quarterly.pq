let
    Raw = Csv.Document(Web.Contents("https://raw.githubusercontent.com/kylie9991/air-demand-excel/main/flights.csv"),
        [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Raw, [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(Headers, {{"year", Int64.Type}, {"month", type text}, {"passengers", Int64.Type}}, "en-US"),
    Calendar = Table.AddColumn(Typed, "MonthStart", each Date.FromText("01 " & [month] & " " & Text.From([year]),
        [Format="dd MMMM yyyy", Culture="en-US"]), type date),
    Checked = if Table.RowCount(Calendar) <> 144 or List.Count(List.Distinct(Calendar[MonthStart])) <> 144
        or List.Min(Calendar[MonthStart]) <> #date(1949,1,1) or List.Max(Calendar[MonthStart]) <> #date(1960,12,1)
        or List.NonNullCount(Calendar[passengers]) <> 144 or List.Min(Calendar[passengers]) <= 0
        then error "Check monthly coverage and passenger counts" else Calendar,
    WithQuarter = Table.AddColumn(Checked, "Quarter", each Date.QuarterOfYear([MonthStart]), Int64.Type),
    Totals = Table.Group(WithQuarter, {"year","Quarter"}, {{"Actual", each List.Sum([passengers]), Int64.Type}}),
    Prior = Table.TransformColumns(Totals, {{"year", each _ + 1, Int64.Type}}),
    JoinPrior = Table.NestedJoin(Totals, {"year","Quarter"}, Prior, {"year","Quarter"}, "Prior", JoinKind.LeftOuter),
    Expanded = Table.ExpandTableColumn(JoinPrior, "Prior", {"Actual"}, {"PriorYear"}),
    Growth = Table.AddColumn(Expanded, "YoY", each if [PriorYear] = null then null else [Actual]/[PriorYear]-1, Percentage.Type),
    Output = Table.Sort(Growth, {{"year", Order.Ascending}, {"Quarter", Order.Ascending}})
in
    Output
