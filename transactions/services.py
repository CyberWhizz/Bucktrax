from decimal import Decimal
from dateutil.relativedelta import relativedelta
import requests
import plotly.graph_objects as go

from django.core.cache import cache
from django.db.models.functions import TruncMonth, TruncWeek, TruncDay
from django.db.models import Sum

from .exceptions import CurrencyConversionError
from .models import Transaction


def calculate_totals(user, interval, flow):
    flows = ["expense", "income"] if flow == "both" else [flow]
    series = []
    for f in flows:
        x, y = calculate_total(user, interval, f)
        print(y)
        y = [convert_from_base(user.currency, a) for a in y]
        print(y)
        series.append({"flow": f, "x": x, "y": y})

    return series


def calculate_total(user, interval, flow):
    interval_funcs = {"day": TruncDay, "week": TruncWeek, "month": TruncMonth}
    TruncInterval = interval_funcs.get(interval, TruncMonth)

    data = list(
        Transaction.objects.filter(user=user, flow=flow)
        .annotate(interval=TruncInterval("date"))
        .values("interval")
        .annotate(total=Sum("amount_base"))
        .order_by("interval")
    )
    intervals = [dict["interval"] for dict in data]
    totals = [dict["total"] for dict in data]

    return intervals, totals


def build_chart(series, chart_type, dtick=None, title=None):
    COLORS = {"expense": "crimson", "income": "forestgreen"}
    CHART_TYPES = {"line": go.Scatter, "bar": go.Bar}

    chart_type = CHART_TYPES.get(chart_type, go.Bar)

    if dtick == "M1":
        htemp = "%{x|%b %Y}, Total: %{y}<extra></extra>"
    else:
        htemp = "%{x|%d %b %Y}, Total: %{y}<extra></extra>"

    fig = go.Figure()
    for data in series:
        flow = data["flow"]
        x = data["x"]
        y = data["y"]
        fig.add_trace(
            chart_type(
                x=x,
                y=y,
                hovertemplate=htemp,
                marker_color=COLORS[flow],
                name=flow.title(),
            )
        )

    fig.update_xaxes(dtick=dtick)
    fig.update_layout(title_text=title)
    fig_html = _set_chart_config(fig)

    return fig_html


def calculate_pie_total(user, flow):
    flows = ["expense", "income"] if flow == "both" else [flow]
    data = []
    for f in flows:
        data.append(
            Transaction.objects.filter(user=user, flow=f)
            .values("category", "category_name")
            .annotate(total=Sum("amount_base"))
            .order_by("-total")
        )

    return data


def build_pie_chart(labels, values, title=None):
    fig = go.Figure(go.Pie(labels=labels, values=values))
    fig.update_layout(title_text=title)
    fig = _set_chart_config(fig)
    return fig


def project_savings(series):
    data = {s["flow"]: dict(zip(s["x"], s["y"])) for s in series}
    expenses = data.get("expense", {})
    incomes = data.get("income", {})

    # get all unique dates from both dicts for iteration
    dates = sorted(set(expenses) | set(incomes))
    month_nets = {}
    total = 0
    for date in dates:
        total += incomes.get(date, 0) - expenses.get(date, 0)
        month_nets[date] = total

    if not month_nets:
        return {}

    # project 6 months into the future
    month_avg = total // len(month_nets)
    last_date = max(month_nets)
    last_total = month_nets[last_date]
    for i in range(1, 7):
        date = last_date + relativedelta(months=i)
        last_total += month_avg
        month_nets[date] = last_total

    return month_nets


def build_projected_chart(data):
    x = [date for date in data]
    y = [total for total in data.values()]
    fig = go.Figure(go.Scatter(x=x, y=y))
    fig.update_xaxes(dtick="M1")
    fig.update_layout(title_text="Projected Monthly Savings")
    fig_html = _set_chart_config(fig)

    return fig_html


def build_placeholder_chart():
    fig = go.Figure()
    fig.update_layout(
        title_text="*Projected Savings only available for interval Monthly and flow Both"
    )
    fig_html = _set_chart_config(fig)

    return fig_html


def get_rate(currency):
    if rate := cache.get(currency):
        return Decimal(rate)

    url = f"https://api.frankfurter.dev/v2/rates?base=usd&quotes={currency}"

    try:
        response = requests.get(url)
        response.raise_for_status()
        rate = response.json()[0]["rate"]
    except requests.exceptions.RequestException as e:
        raise CurrencyConversionError(f"Could not fetch the rate. {e}")
    except KeyError as e:
        raise CurrencyConversionError(f"Invalid key {e}")

    cache.set(currency, rate, 86000)
    return Decimal(rate)
    

def convert_to_base(currency, amount):
    if currency == "USD":
        return amount
    return round(amount / get_rate(currency), 2)


def convert_from_base(currency, amount):
    if currency == "USD":
        return amount
    return round(amount * get_rate(currency), 2)

    
def _set_chart_config(fig):
    fig_html = fig.to_html(
        config={
            "modeBarButtonsToRemove": [
                "lasso2d",
                "pan",
                "select",
                "zoom",
                "sendChartToCloud",
            ]
        },
        full_html=False,
    )
    return fig_html