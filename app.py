import random
import base64
from pathlib import Path
import re
from html import escape
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from board_data import board_names
from board_simulator import simulate_monopoly
from property_data import properties
from analysis import (generate_all_strategies, analyze_properties,
                      compare_development_levels, calculate_marginal_efficiency)
from optimization import prepare_strategies, optimize_portfolio
from game_advisor import identify_monopolies, optimize_development
from validation import (analyze_convergence, run_independent_simulations,
                        calculate_confidence_intervals, analyze_strategy_stability,
                        summarize_strategy_stability)

st.set_page_config(page_title='Monopoly Moneyball', page_icon='🎲', layout='wide')

# Board-inspired visual identity.
st.markdown("""<style>
@import url('https://fonts.googleapis.com/css2?family=Josefin+Sans:wght@400;500;600;700&family=Roboto+Condensed:wght@400;500;600;700&display=swap');
:root {color-scheme:light;}
.stApp, [data-testid="stHeader"], [data-testid="stSidebar"] {background:#C8D9C1;color:#20251F;}
[data-testid="stMainBlockContainer"] {max-width:1320px;padding-top:2.5rem;}
.stApp, .stApp p, .stApp label, .stApp input, .stApp button, .stApp textarea {font-family:'Roboto Condensed',sans-serif;}
.stApp h1,.stApp h2,.stApp h3,.stApp h4,.mm-title {font-family:'Josefin Sans',sans-serif;font-weight:700;text-transform:uppercase;letter-spacing:.015em;color:#20251F;}
.stApp p,.stApp label {color:#20251F;}
[data-testid="stCaptionContainer"] p {color:#465743;}
[data-testid="stSidebar"] {border-right:1px solid #71836D;}
[data-testid="stMetric"] {background:#C8D9C1;border-top:1px solid #71836D;padding:12px 0;border-radius:0;}
[data-testid="stMetricValue"] {color:#20251F;font-family:'Roboto Condensed',sans-serif;}
[data-testid="stRadio"] [role="radiogroup"] {gap:.5rem;flex-wrap:wrap;}
[data-testid="stRadio"] label {padding:4px 7px;}
[data-testid="stExpander"], [data-testid="stVerticalBlockBorderWrapper"] {border-color:#71836D;border-radius:0;}
.stButton button,.stDownloadButton button {border-radius:0;font-weight:600;}
.stButton button[kind="primary"] {background:#B91E28;color:white;border:1px solid #9D1820;}
.stButton button[kind="primary"] p {color:white;}
/* Compact wordmark and real button-based browser tabs. */
.st-key-home_logo button {background:#B91E28!important;border:1px solid #981820!important;color:white!important;min-height:0!important;height:58px!important;padding:3px 8px 12px!important;}
.st-key-home_logo button p {font-size:0!important;line-height:0!important;white-space:normal!important;overflow:visible!important;margin:0!important;}
.st-key-home_logo button p::after {content:"MONOPOLY\\A MONEYBALL";white-space:pre;font-family:'Josefin Sans',sans-serif;font-weight:700;font-size:15px;line-height:1.05;letter-spacing:-.045em;color:white;display:block;}
.st-key-mm_header {border-bottom:1px solid #81947A;padding-bottom:0;margin-bottom:0;}
.st-key-mm_nav [data-testid="stHorizontalBlock"] {gap:3px!important;align-items:end!important;}
.st-key-mm_nav button {min-height:42px!important;padding:6px 3px!important;border:1px solid #9AAD93!important;border-bottom:0!important;border-radius:9px 9px 0 0!important;background:#B8CBB1!important;color:#20251F!important;box-shadow:none!important;}
.st-key-mm_nav button p {font-size:13px!important;line-height:1.15!important;white-space:normal!important;overflow:visible!important;text-overflow:clip!important;color:#20251F!important;}
.st-key-mm_nav button[kind="primary"] {background:#C8D9C1!important;border-color:#81947A!important;border-bottom:2px solid #C8D9C1!important;}
.st-key-mm_nav button[kind="primary"] p {font-weight:700!important;color:#20251F!important;}
.st-key-mm_nav button:hover {background:#D5E2CF!important;}
.mm-hero {padding:8px 0 0;max-width:850px;}
.mm-hero h1 {font-size:clamp(32px,4.4vw,62px);line-height:1.02;margin:8px 0 12px;padding:0;}
.mm-kicker {font-size:12px;letter-spacing:2px;font-weight:700;}
.st-key-mm_home [data-testid="stVerticalBlock"] {gap:.45rem;}
.st-key-mm_home h1 {padding:0!important;margin:8px 0 12px!important;}
.st-key-mm_home p {margin:0 0 10px!important;}

.mm-card {background:#C8D9C1;border:1px solid #71836D;border-radius:0;overflow:hidden;margin-bottom:12px;color:#20251F;}
.mm-card-body {padding:14px;}
.mm-properties {font-size:13px;min-height:44px;}
.mm-dev {font-size:14px;font-weight:700;margin:8px 0;}
.mm-numbers {display:grid;grid-template-columns:1fr 1fr;gap:8px;margin:10px 0;}
.mm-numbers small,.mm-foot {color:#465743;font-size:12px;}
.mm-numbers b {display:block;font-size:20px;color:#20251F;}
.mm-foot {border-top:1px solid #71836D;padding-top:9px;}
.mm-deed {border:1px solid #71836D;min-height:132px;padding:15px;border-top:14px solid var(--deed);}
.mm-deed h3 {font-size:18px;margin:0 0 8px;}
.mm-deed p {margin:0;line-height:1.45;}

.mm-property-name {background:var(--group);color:var(--ink);padding:7px 8px;font-weight:700;text-align:center;border:1px solid #71836D;font-size:15px;}
.mm-result-card {border:1px solid #71836D;background:#C8D9C1;min-width:0;}
.mm-result-body {padding:8px;text-align:center;font-size:14px;}
.mm-pieces {display:flex;align-items:center;justify-content:center;gap:3px;min-height:25px;flex-wrap:wrap;}
.mm-pieces svg {width:21px;height:22px;}
.mm-pieces svg.hotel {width:30px;}
.mm-result-grid {display:grid;grid-template-columns:repeat(auto-fit,minmax(175px,1fr));gap:8px;margin:6px 0 12px;}
.mm-action {font-weight:700;margin-top:4px;}
.st-key-mm_existing [data-testid="stVerticalBlock"] {gap:.35rem;}
.st-key-mm_existing [data-testid="stHorizontalBlock"] {gap:.6rem;}
.st-key-mm_nav .st-key-mm_tab_0 button {border-top:5px solid #81947A!important;}
.st-key-mm_nav .st-key-mm_tab_1 button {border-top:5px solid #B91E28!important;}
.st-key-mm_nav .st-key-mm_tab_2 button {border-top:5px solid #F7941D!important;}
.st-key-mm_nav .st-key-mm_tab_3 button {border-top:5px solid #AAE0FA!important;}
.st-key-mm_nav .st-key-mm_tab_4 button {border-top:5px solid #D93A96!important;}
.st-key-mm_nav .st-key-mm_tab_5 button {border-top:5px solid #E1CC32!important;}
.st-key-mm_nav .st-key-mm_tab_6 button {border-top:5px solid #498E63!important;}

[data-testid="stAlert"], [data-testid="stAlertContainer"], [data-testid="stAlert"] [role="alert"] {background:#B8CBB1!important;color:#20251F!important;border-radius:0!important;}
[data-testid="stAlert"] {border-left:4px solid #71836D;}
.st-key-mm_nav .st-key-mm_tab_7 button {border-top:5px solid #955436!important;}
.mm-story {padding:12px 0 4px;background:transparent;border:0;}
.st-key-mm_home_story {padding:0 0 0 24px;border-left:1px solid #81947A;}
.st-key-mm_home_story [data-testid="stVerticalBlock"] {gap:1rem!important;}
.st-key-home_about {margin-top:8px!important;}
.mm-about-art {border:1px solid #81947A;padding:14px;margin:0 0 14px;}
.mm-about-art svg {display:block;width:100%;height:auto;}
.mm-about-art h3 {font-size:18px;margin:12px 0 4px;padding:0;}
.mm-about-art p {font-size:15px;margin:0;}
.mm-story h2 {font-size:25px;margin:0 0 12px;padding:0;}
.mm-story p {font-size:18px;line-height:1.55;}
.mm-term {border-bottom:1px dotted #465743;cursor:help;}
</style>""", unsafe_allow_html=True)

import plotly.io as pio
pio.templates['moneyball'] = go.layout.Template(layout=dict(
    paper_bgcolor='#C8D9C1', plot_bgcolor='#C8D9C1',
    font=dict(color='#20251F',size=14,family='Roboto Condensed, Arial'),
    title=dict(font=dict(size=19,color='#20251F',family='Josefin Sans, Arial')),
    xaxis=dict(gridcolor='#A7BBA0'), yaxis=dict(gridcolor='#A7BBA0'),
    colorway=['#386B48','#B91E28','#966126','#356C99','#875477'],
    margin=dict(l=25,r=25,t=65,b=35)))
pio.templates.default = 'plotly_white+moneyball'

COLORS = dict(zip(['Brown','Light Blue','Pink','Orange','Red','Yellow','Green','Dark Blue'],
                  ['#955436','#AAE0FA','#D93A96','#F7941D','#ED1B24','#FEF200','#1FB25A','#0072BB']))

TERM_HELP = {
    'Expected Rent': 'Landing probability × rent, summed over owned properties.',
    'Expected rent ($)': 'Landing probability × rent, summed over owned properties.',
    'Expected Rent / Landing': 'Average rent across all recorded board landings.',
    'Additional rent / landing': 'Expected rent after building minus expected rent before.',
    'Investment Efficiency': 'Expected rent ÷ total purchase and building cost.',
    'Rent Efficiency': 'Expected base rent ÷ property price.',
    'Property Efficiency': 'Expected base rent ÷ property price.',
    'Efficiency (%)': 'Expected rent ÷ investment × 100.',
    'Marginal Efficiency': 'Extra expected rent ÷ extra building cost.',
    'Marginal Efficiency (%)': 'Extra expected rent ÷ extra building cost × 100.',
    'Landing Probability': 'Landings on this space ÷ all recorded landings.',
    'Probability (%)': 'Percentage of recorded landings on this space.',
    'Total Investment': 'Property purchase prices plus construction costs.',
    'Remaining Budget': 'Starting budget minus total investment.',
    'Spendable cash': 'Cash on hand minus the cash reserve.',
    'Construction cost': 'Total cost of recommended building purchases.',
    'Cash remaining': 'Cash on hand minus construction cost.',
    'Mean Probability': 'Average landing probability across independent runs.',
    'Standard Deviation': 'How much estimates vary between runs.',
    'Standard Error': 'Estimated uncertainty in the mean.',
    'Lower CI': 'Lower endpoint of the 95% confidence interval.',
    'Upper CI': 'Upper endpoint of the 95% confidence interval.',
    'Margin of Error': 'Half the width of the confidence interval.',
    'Average Efficiency (%)': 'Mean best expected rent per dollar invested × 100.',
    'Average Investment Efficiency': 'Mean best efficiency across simulation runs.',
    'Win Percentage': 'Percentage of runs where this group ranked first.',
    'Average Rank': 'Mean ranking across independent runs.',
}
def term_help(label):
    key = label.lower().replace(' ($)', '')
    return next((v for k,v in TERM_HELP.items() if k.lower()==key), None)

def term(label):
    tip = term_help(label)
    return f'<span class="mm-term" tabindex="0" title="{escape(tip, quote=True)}">{escape(label)}</span>' if tip else escape(label)

def data_table(df, **kwargs):
    config = {c: st.column_config.Column(help=term_help(c)) for c in df.columns if isinstance(c,str) and term_help(c)}
    return st.dataframe(df, column_config=config, **kwargs)

def chart(container, fig, description, **kwargs):
    # Format only monetary fields, leaving percentages and counts unchanged.
    money_fields = {'cost', 'rent', 'expected rent', 'expected rent ($)',
                    'total investment', 'price', 'base rent', 'capital allocation'}
    def money_hover(match):
        label, token = match.groups()
        if label.strip().lower() not in money_fields:
            return match.group(0)
        field = token.split(':', 1)[0].rstrip('}')
        return label + '=$' + field + ':,.2f}'
    # Append a concise definition to the native Plotly hover labels where relevant.
    for trace in fig.data:
        template = getattr(trace, 'hovertemplate', None)
        if template:
            template = re.sub(r'([^<>\n=]+)=(%\{[^}]+\})', money_hover, template)
            if trace.type == 'pie' and fig.layout.title.text == 'Capital allocation':
                template = '%{label}<br>Investment: $%{value:,.2f}<extra></extra>'
            trace.hovertemplate = template
            tips = []
            for label in ('Expected rent', 'Efficiency (%)', 'Marginal Efficiency (%)', 'Probability (%)'):
                if label.lower() in template.lower():
                    tip = term_help(label)
                    if tip and tip not in tips: tips.append(tip)
            if tips:
                note = '<br>' + '<br>'.join(tips)
                trace.hovertemplate = template.replace('<extra>', note+'<extra>',1) if '<extra>' in template else template+note
    container.plotly_chart(fig, **kwargs)
    container.caption(description)

def development(n):
    return 'Hotel' if n == 5 else 'Undeveloped' if n == 0 else f'{n} house' + ('s' if n != 1 else '')

def property_heading(index):
    prop = properties[index]
    group = prop['color_group']
    ink = '#20251F' if group in ['Light Blue','Yellow','Orange','Green'] else '#FFFFFF'
    return f'<div class="mm-property-name" style="--group:{COLORS[group]};--ink:{ink}">{escape(prop["name"])}</div>'


def pieces(level):
    house = '<svg viewBox="0 0 28 28" aria-hidden="true"><path d="M2 12 L14 3 L26 12 L26 25 L2 25 Z" fill="#38834C" stroke="#235631"/><path d="M14 3 L26 12 L20 15 L8 7 Z" fill="#23673B"/></svg>'
    hotel = '<svg class="hotel" viewBox="0 0 40 28" aria-hidden="true"><path d="M2 12 L12 3 L38 3 L38 25 L2 25 Z" fill="#C32130" stroke="#8C1822"/><path d="M2 12 L12 3 L38 3 L28 12 Z" fill="#E14A4D"/></svg>'
    return '<div class="mm-pieces">' + (hotel if level == 5 else house * level if level else '—') + '</div>'


def result_card(index, before, after):
    action = 'No change' if before == after else 'Upgrade to hotel' if after == 5 else f'Add {after-before} ' + ('house' if after-before == 1 else 'houses')
    return (f'<div class="mm-result-card">{property_heading(index)}<div class="mm-result-body">'
            f'{pieces(after)}<div>{development(before)} → {development(after)}</div>'
            f'<div class="mm-action">{action}</div></div></div>')


@st.cache_data
def load_data():
    random.seed(422)
    sim = simulate_monopoly(100000)
    strategies = generate_all_strategies(properties, sim['landing_counts'])
    return sim, strategies, prepare_strategies(strategies, properties)

@st.cache_data(max_entries=64)
def solve(grouped, budget, houses, hotels):
    dp = optimize_portfolio(grouped, budget, houses, hotels)
    key = max(dp, key=lambda k: (dp[k]['rent'], -k[0]))
    return key, dp[key]

@st.cache_data(max_entries=16)
def solve_advisor(owned, current, counts, cash, reserve, bank_h, bank_t):
    return optimize_development(owned, current, counts, cash, reserve, bank_h, bank_t)

@st.cache_data
def validation_data():
    convergence = analyze_convergence([100,1000,10000,100000,1000000])
    runs = run_independent_simulations()
    confidence = calculate_confidence_intervals(runs)
    stability = summarize_strategy_stability(analyze_strategy_stability(runs))
    return convergence, confidence, stability

def board_position(i):
    if i <= 10: return 10-i, 0
    if i <= 20: return 0, i-10
    if i <= 30: return i-20, 10
    return 10, 40-i

def board_chart(board):
    z = [[None]*11 for _ in range(11)]
    labels = [['']*11 for _ in range(11)]
    hover = [['']*11 for _ in range(11)]
    short = ['GO','Medit.','Chest','Baltic','Tax','Reading','Oriental','Chance','Vermont','Conn.','Jail','St. Charles','Electric','States','Virginia','Penn. RR','St. James','Chest','Tennessee','New York','Parking','Kentucky','Chance','Indiana','Illinois','B&O RR','Atlantic','Ventnor','Water','Marvin','Go to Jail','Pacific','N. Carolina','Chest','Penn. Ave','Short Line','Chance','Park Place','Tax','Boardwalk']
    for i, row in board.iterrows():
        x,y = board_position(i)
        p = row['Probability (%)']
        z[y][x] = p
        labels[y][x] = f'{short[i]}<br>{p:.2f}%'
        info = f"{row['Space']} (#{i})<br>Landing probability: {p:.3f}%"
        if i in properties:
            prop = properties[i]
            info += f"<br>Price: ${prop['price']:,.2f}<br>Base rent: ${prop['rent']:,.2f}"
        hover[y][x] = info
    fig = go.Figure(go.Heatmap(z=z, text=labels, customdata=hover,
        texttemplate='%{text}', textfont=dict(size=10), hovertemplate='%{customdata}<extra></extra>',
        hoverongaps=False, colorscale='Greens', zmin=0, xgap=2, ygap=2,
        colorbar=dict(title='Landing %')))
    fig.add_annotation(x=5,y=5,text='<b>MONOPOLY<br>MONEYBALL</b><br>Landing probability heatmap',showarrow=False,font=dict(size=25,family='Josefin Sans, Arial'))
    fig.update_xaxes(visible=False,range=[-.5,10.5],constrain='domain')
    fig.update_yaxes(visible=False,range=[-.5,10.5],scaleanchor='x',scaleratio=1)
    fig.update_layout(height=720,margin=dict(l=10,r=10,t=10,b=10))
    return fig

sim, strategies, grouped = load_data()
counts = sim['landing_counts']
board = pd.DataFrame({'Board Index':range(40),'Space':board_names,'Landings':counts})
board['Probability (%)'] = board['Landings']/sum(counts)*100
board['Label'] = board['Board Index'].astype(str)+' · '+board['Space']


PAGES = ['Home','Live Game Advisor','Portfolio Optimizer','Board Analytics',
         'Investment Analysis','Statistical Validation','Methodology','About Me']

def navigate(destination):
    st.session_state['mm_page'] = destination

if 'mm_page' not in st.session_state:
    st.session_state['mm_page'] = 'Home'
def numeric_control(label, low, high, default, step, key):
    """Keep a slider and exact numeric entry in sync; number input includes +/- ."""
    number_key, slider_key = key + '_number', key + '_slider'
    current_value = max(low, min(high, st.session_state.get(number_key, default)))
    if st.session_state.get(number_key) != current_value:
        st.session_state[number_key] = current_value
    if st.session_state.get(slider_key) != current_value:
        st.session_state[slider_key] = current_value
    def sync(source, target):
        st.session_state[target] = st.session_state[source]
    st.markdown(f'**{label}**')
    left, right = st.columns([3, 2], vertical_alignment='center')
    if low == high:
        left.caption(f'Fixed at {low}')
        right.number_input(label, min_value=low, max_value=high, step=step,
                           key=number_key, label_visibility='collapsed', disabled=True)
        return low
    # A unit-resolution slider preserves exact manually entered dollar amounts.
    left.slider(label, low, high, step=1, key=slider_key,
                on_change=sync, args=(slider_key, number_key), label_visibility='collapsed')
    right.number_input(label, min_value=low, max_value=high, step=step,
                       key=number_key, on_change=sync, args=(number_key, slider_key),
                       label_visibility='collapsed')
    return st.session_state[number_key]

page = st.session_state['mm_page']
if page not in PAGES:
    page = 'Home'
    navigate(page)
with st.container(key='mm_header'):
    logo, nav = st.columns([1, 8], vertical_alignment='bottom')
    logo.button('MONOPOLY MONEYBALL', key='home_logo', on_click=navigate,
                args=('Home',), use_container_width=True)
    with nav:
        with st.container(key='mm_nav'):
            for i, (col, destination) in enumerate(zip(st.columns([.65,1.35,1.4,1.1,1.4,1.45,1.05,.85]), PAGES)):
                col.button(destination, key=f'mm_tab_{i}',
                           type='primary' if page == destination else 'secondary',
                           on_click=navigate, args=(destination,), use_container_width=True)

if page == 'Home':
    with st.container(key='mm_home'):
        intro, graphic = st.columns([1, 1], vertical_alignment='center')
        with intro:
            st.markdown("""<div class="mm-hero">
            <div class="mm-kicker">THE SCIENCE OF THE GAME</div>
            <h1>MONOPOLY<br>MONEYBALL</h1>
            <p style="font-size:23px;font-weight:600">Play smarter. Not luckier.</p>
            <p style="font-size:18px">What if you could make better Monopoly decisions using math? Explore where players land, which properties earn the most, and what to build next.</p>
            </div>""", unsafe_allow_html=True)
            st.button('Try the Live Game Advisor →', type='primary', key='home_advisor',
                      on_click=navigate, args=('Live Game Advisor',))
        with graphic:
            with st.container(key='mm_home_story'):
                st.markdown("""<div class="mm-story"><div class="mm-kicker">BEHIND THE PROJECT</div>
                <h2>WHY I BUILT THIS</h2>
                <p>I love strategy games, and Monopoly made me curious: how much of winning is luck, and how much is a decision you can improve?</p>
                <p>As a computer science student at Columbia, I wanted to explore that question through programming and statistics, then build something people could actually use.</p></div>""", unsafe_allow_html=True)
                st.button('About me & the project →', key='home_about', on_click=navigate, args=('About Me',))
    st.divider()
    st.header('Explore the board')
    sections = [
        ('Portfolio Optimizer','Find the best properties to buy with your budget.','#F7941D'),
        ('Board Analytics','Discover where players land most often.','#AAE0FA'),
        ('Investment Analysis','See which properties give you the most for your money.','#D93A96'),
        ('Statistical Validation','Find out how reliable the numbers really are.','#E1CC32'),
        ('Methodology','Learn how the calculations work behind the scenes.','#498E63'),
    ]
    for start in range(0,len(sections),3):
        for col,(name,description,color) in zip(st.columns(3),sections[start:start+3]):
            with col:
                st.markdown(f'<div class="mm-deed" style="--deed:{color}"><h3>{name}</h3><p>{description}</p></div>',unsafe_allow_html=True)
                st.button('Explore '+name, key='home_'+name, on_click=navigate,
                          args=(name,), use_container_width=True)
    st.divider()
    st.markdown('Created by Nupur Khandelwal · Computer Science at Columbia University  |  [GitHub](https://github.com/nupur-khandelwal/monopoly_moneyball) · [LinkedIn](https://linkedin.com/in/nupur-khandelwal-columbia-cs)')

if page == 'Portfolio Optimizer':
    st.header('Investment Parameters')
    a,b,c = st.columns(3)
    with a:
        budget = numeric_control('Investment Budget ($)',0,5000,3000,100,'budget')
    with b:
        houses = numeric_control('Available Houses',0,32,32,1,'portfolio_houses')
    with c:
        hotels = numeric_control('Available Hotels',0,12,12,1,'portfolio_hotels')
    st.caption('Choose a budget up to $5,000 for a typical game scenario. The optimizer assumes you can buy complete color groups at listed prices.')

if page == 'Portfolio Optimizer':
    with st.spinner('Optimizing portfolio...'):
        (cost,h_used,t_used), state = solve(grouped,budget,houses,hotels)
    rent = state['rent']
    portfolio = state['portfolio']
    st.header('Optimal Investment Portfolio')
    st.markdown(' · '.join(term(t) for t in ['Expected Rent','Investment Efficiency']), unsafe_allow_html=True)
    for col,label,value in zip(st.columns(3),['Total Investment','Expected Rent / Landing','Remaining Budget'],[f'${cost:,}',f'${rent:,.2f}',f'${budget-cost:,}']):
        col.metric(label,value,help=term_help(label))
    for col,label,value in zip(st.columns(4),['Houses Used','Hotels Used','Color Groups','Investment Efficiency'],[f'{h_used}/{houses}',f'{t_used}/{hotels}',f'{len(portfolio)}/8',f'{100*rent/cost if cost else 0:.2f}%']):
        col.metric(label,value,help=term_help(label))
    st.caption('Expected rent is averaged over all recorded board landings, not just landings on owned properties.')
    st.header('Recommended Investments')
    if not portfolio:
        st.info('No complete color groups can be purchased under these constraints.')
    else:
        df = pd.DataFrame(portfolio).sort_values('rent',ascending=False).reset_index(drop=True)
        df['Efficiency (%)'] = df['rent']/df['cost']*100
        for start in range(0,len(df),4):
            cols = st.columns(4)
            for col,(_,r) in zip(cols,df.iloc[start:start+4].iterrows()):
                name = r['color_group']
                fg = '#111' if name in ['Light Blue','Yellow','Orange','Green'] else '#fff'
                names = ' · '.join(escape(str(p['name'])) for p in properties.values() if p['color_group'] == name)
                level = int(r['houses'])
                dev = 'Undeveloped monopoly' if level == 0 else 'Hotel on each property' if level == 5 else f'{level} house(s) per property'
                share = 100*r['rent']/rent if rent else 0
                col.markdown(f'''<div class="mm-card"><div style="background:{COLORS[name]};color:{fg};padding:10px;text-align:center;font-weight:800;letter-spacing:1px">{name.upper()}</div><div class="mm-card-body"><div class="mm-properties">{names}</div><div class="mm-dev">{dev}</div><div class="mm-numbers"><div><small>{term("Total Investment")}</small><b>${r['cost']:,.0f}</b></div><div><small>{term("Expected Rent / Landing")}</small><b>${r['rent']:,.2f}</b></div></div><div class="mm-foot">{share:.1f}% of portfolio rent<br>Houses: {r['houses_required']} · Hotels: {r['hotels_required']}</div></div></div>''', unsafe_allow_html=True)
        st.header('Portfolio Breakdown')
        a,b = st.columns(2)
        chart(a, px.pie(df,names='color_group',values='cost',color='color_group',color_discrete_map=COLORS,hole=.55,title='Capital allocation'), 'See how your budget is split among the selected color groups.', use_container_width=True, theme=None)
        chart(b, px.bar(df,x='color_group',y='rent',color='color_group',color_discrete_map=COLORS,title='Expected rent contribution',labels={'color_group':'Color group','rent':'Expected rent ($)'},text_auto='.2f').update_layout(showlegend=False), 'Compare how much each selected group adds to average rental income.', use_container_width=True, theme=None)
        chart(st, px.bar(df.sort_values('Efficiency (%)'),x='Efficiency (%)',y='color_group',color='color_group',color_discrete_map=COLORS,orientation='h',title='Investment efficiency',text_auto='.2f').update_layout(showlegend=False), 'Compare expected rent earned per dollar invested in each selected group.', use_container_width=True, theme=None)
        with st.expander('Detailed Investment Data'):
            display = df.copy()
            display['houses'] = display['houses'].map(development)
            display = display.rename(columns={'color_group':'Color Group','houses':'Development per Property','cost':'Investment ($)','rent':'Expected Rent / Landing ($)','houses_required':'Houses Used','hotels_required':'Hotels Used'})
            data_table(display.round(3),hide_index=True)
            st.download_button('Download Portfolio CSV',display.to_csv(index=False),'monopoly_portfolio.csv','text/csv')
    st.header('Resource Utilization')
    for col,label,used,limit in zip(st.columns(3),['Capital','Houses','Hotels'],[cost,h_used,t_used],[budget,houses,hotels]):
        col.write(f'{label}: {used:,} / {limit:,}')
        col.progress(float(used/limit) if limit else 0.0)
    if portfolio:
        st.header('Portfolio Insights')
        st.info(f"{df.iloc[0]['color_group']} contributes the most expected rent.")
        if budget>cost and h_used==houses and t_used==hotels:
            st.warning('Both building limits are reached. Additional capital alone may not improve rent.')
        if cost==budget: st.info('All available capital has been allocated.')

elif page == 'Live Game Advisor':
    st.header('Live Game Development Advisor')
    st.write('Enter your actual game state to find a legal sequence of building purchases that increases expected rent.')
    st.caption('Only colored properties are modeled. Assumes all owned properties are unmortgaged. No trades or building sales.')
    a,b = st.columns(2)
    with a:
        cash = numeric_control('Cash on hand ($)',0,5000,1200,100,'advisor_cash')
    with b:
        reserve = numeric_control('Minimum cash reserve ($)',0,min(cash,2000),min(cash,300),100,'advisor_reserve')
    st.metric('Spendable cash', f'${max(0,cash-reserve):,}', help=term_help('Spendable cash'))
    st.subheader('1. Select properties you own')
    owned = []
    for start_group in range(0, len(COLORS), 4):
        for col, group in zip(st.columns(4), list(COLORS)[start_group:start_group+4]):
            fg = '#111' if group in ['Light Blue','Yellow','Orange','Green'] else '#fff'
            col.markdown(f'<div style="background:{COLORS[group]};color:{fg};padding:8px;border-radius:0;font-weight:700">{group}</div>', unsafe_allow_html=True)
            for i,p in properties.items():
                if p['color_group'] == group and col.checkbox(p['name'], key=f'advisor_owned_{i}'):
                    owned.append(i)
    monopolies = identify_monopolies(owned)
    st.write('Complete monopolies: ' + (', '.join(monopolies) if monopolies else 'None'))
    st.subheader('2. Existing buildings')
    current = {}
    with st.container(key='mm_existing'):
        for group in monopolies:
            members = [i for i in owned if properties[i]['color_group'] == group]
            cols = st.columns(4)
            for col,i in zip(cols, members):
                with col:
                    st.markdown(property_heading(i), unsafe_allow_html=True)
                    current[i] = st.number_input(properties[i]['name'], min_value=0, max_value=5, value=0, step=1, key=f'advisor_existing_{i}', label_visibility='collapsed')
                    st.markdown(pieces(current[i]), unsafe_allow_html=True)
                    st.caption(development(current[i]))
    used_houses = sum(v for v in current.values() if v < 5)
    used_hotels = sum(v == 5 for v in current.values())
    st.subheader('3. Buildings still available at the bank')
    st.caption('Subtract buildings owned by opponents as well as your own. The defaults assume opponents own none.')
    if used_houses > 32 or used_hotels > 12:
        st.error('Your existing buildings exceed the total bank supply.')
        st.stop()
    a,b = st.columns(2)
    max_h, max_t = 32-used_houses, 12-used_hotels
    with a:
        bank_h = numeric_control('Bank houses',0,max_h,max_h,1,f'advisor_h_{max_h}')
    with b:
        bank_t = numeric_control('Bank hotels',0,max_t,max_t,1,f'advisor_t_{max_t}')
    eligible = monopolies
    # Conservative workload bound until large-state performance is benchmarked.
    from math import prod
    state_bound = prod(1 + 5*(2**sum(properties[i]['color_group']==g for i in owned)-1) for g in eligible)
    if state_bound > 250000:
        st.warning('This game has too many eligible development states for the current online solver. Large portfolios are temporarily unsupported.')
    signature = (tuple(owned), tuple(sorted(current.items())), cash, reserve, bank_h, bank_t)
    if st.button('Optimize development', type='primary', disabled=state_bound > 250000):
        st.session_state['advisor_run'] = signature
    if state_bound <= 250000 and st.session_state.get('advisor_run') == signature:
        try:
            with st.spinner('Searching legal construction sequences...'):
                result = solve_advisor(owned, current, counts, cash, reserve, bank_h, bank_t)
        except ValueError as exc:
            st.error(str(exc))
        else:
            st.subheader('Recommended development')
            moves = result['recommendations']
            if not moves:
                st.info('No rent-improving legal building purchases found within your constraints.')
            changed = [i for i in owned if result['final_development'][i] != current.get(i,0)]
            unchanged = [i for i in owned if i not in changed]
            if changed:
                st.markdown('<div class="mm-result-grid">' + ''.join(result_card(i,current.get(i,0),result['final_development'][i]) for i in changed) + '</div>', unsafe_allow_html=True)
                st.caption('These are target building levels, not the purchase order. Download the plan for the legal construction sequence.')
                rows = [{'Step':j,'Property':m['property'],'From':development(m['from_level']),'To':development(m['to_level']),'Cost ($)':m['cost'],'Cash left ($)':m['cash_remaining'],'Bank houses':m['houses_remaining'],'Bank hotels':m['hotels_remaining']} for j,m in enumerate(moves,1)]
                st.download_button('Download construction plan',pd.DataFrame(rows).to_csv(index=False),'development_plan.csv','text/csv')
            if unchanged:
                with st.expander('Properties with no recommended changes'):
                    st.markdown('<div class="mm-result-grid">' + ''.join(result_card(i,current.get(i,0),result['final_development'][i]) for i in unchanged) + '</div>', unsafe_allow_html=True)
            st.caption(f"Bank houses remaining: {result['remaining_houses']} · Bank hotels remaining: {result['remaining_hotels']}")
            st.subheader('Investment analysis')
            for col,label,value in zip(st.columns(4), ['Construction cost','Cash remaining','Expected rent / landing','Additional rent / landing'], [f"${result['total_spent']:,}",f"${result['remaining_cash']:,}",f"${result['final_expected_rent']:.2f}",f"${result['expected_rent_gain']:.2f}"]):
                col.metric(label,value,help=term_help(label))
            st.caption('Expected rent is averaged over recorded board landings; it is not guaranteed income or profit.')
            comparison = pd.DataFrame({'Scenario':['Before','After'], 'Expected rent ($)':[result['current_expected_rent'],result['final_expected_rent']]})
            chart(st, px.bar(comparison,x='Scenario',y='Expected rent ($)',text_auto='.2f',title='Expected rental income per landing'), 'See how much the recommended construction increases average rent.', use_container_width=True, theme=None)

elif page == 'Board Analytics':
    st.header('Where do players land?')
    for col,label,value in zip(st.columns(4),['Simulated Turns','Dice Rolls','Recorded Landings','Jail Visits'],[sim['num_turns'],sim['total_rolls'],sum(counts),sim['jail_visits']]):
        col.metric(label,f'{value:,}')
    chart(st, board_chart(board), 'Darker squares show where players land more often; hover for individual probabilities.', use_container_width=True, theme=None)
    st.caption('Hover over a square for its simulated probability and property details. Color intensity indicates recorded landing frequency.')
    fig = px.bar(board,x='Board Index',y='Probability (%)',title='Landing probability by board position')
    fig.add_hline(y=2.5,line_dash='dash',annotation_text='Uniform reference: 2.5%')
    chart(st, fig, 'Compare landing frequencies against an equal-chance baseline of 2.5%.', use_container_width=True, theme=None)
    st.subheader('Most visited spaces')
    data_table(board.drop(columns='Label').sort_values('Probability (%)',ascending=False).round(4),hide_index=True)
    st.download_button('Download Board Data',board.drop(columns='Label').to_csv(index=False),'board_probabilities.csv','text/csv')

elif page == 'Investment Analysis':
    st.header('Property Investment Analysis')
    st.markdown(' · '.join(term(t) for t in ['Property Efficiency','Expected Rent','Investment Efficiency','Marginal Efficiency']), unsafe_allow_html=True)
    prop = analyze_properties(counts).copy()
    prop['Efficiency (%)'] = prop['Rent Efficiency']*100
    chart(st, px.bar(prop.sort_values('Efficiency (%)'),x='Efficiency (%)',y='Property',color='Color Group',color_discrete_map=COLORS,orientation='h',title='Individual property efficiency (base rent)',height=650), 'Compare undeveloped properties by expected base rent per dollar of purchase price.', use_container_width=True, theme=None)
    with st.expander('Individual Property Data'):
        data_table(prop.round(4),hide_index=True)
    st.header('Development Strategy Explorer')
    group = st.selectbox('Choose a color group',list(COLORS))
    dev = calculate_marginal_efficiency(compare_development_levels(properties,group,counts)).sort_values('Houses').copy()
    dev['Development'] = dev['Houses'].map(development)
    dev['Efficiency (%)'] = dev['Investment Efficiency']*100
    dev['Marginal Efficiency (%)'] = dev['Marginal Efficiency']*100
    a,b = st.columns(2)
    chart(a, px.line(dev,x='Development',y='Expected Rent',markers=True,title='Expected rent by development',color_discrete_sequence=[COLORS[group]]), 'See how average rental income changes as you add buildings.', use_container_width=True, theme=None)
    chart(b, px.line(dev,x='Development',y='Efficiency (%)',markers=True,title='Investment efficiency',color_discrete_sequence=[COLORS[group]]), 'Find the building level that gives the most expected rent per dollar invested.', use_container_width=True, theme=None)
    chart(st, px.bar(dev.iloc[1:],x='Development',y='Marginal Efficiency (%)',title='Incremental rent per additional dollar invested',color_discrete_sequence=[COLORS[group]]), 'See which next building level gives the largest extra rent per extra dollar.', use_container_width=True, theme=None)
    st.caption('Marginal efficiency compares each development level with the preceding level. It is undefined for the initial purchase.')
    data_table(dev.round(4),hide_index=True)
    st.header('Best Development Level by Color Group')
    best = strategies.loc[strategies.groupby('Color Group')['Investment Efficiency'].idxmax()].copy() if strategies.index.is_unique else strategies.sort_values('Investment Efficiency',ascending=False).drop_duplicates('Color Group').copy()
    best['Development'] = best['Houses'].map(development)
    best['Efficiency (%)'] = best['Investment Efficiency']*100
    chart(st, px.bar(best.sort_values('Efficiency (%)'),x='Efficiency (%)',y='Color Group',color='Color Group',color_discrete_map=COLORS,orientation='h',hover_data=['Development','Total Investment'],title='Best efficiency achievable within each group').update_layout(showlegend=False), 'Compare each color group at its most cost-efficient building level.', use_container_width=True, theme=None)

elif page == 'Statistical Validation':
    st.header('Statistical Validation')
    st.markdown(' · '.join(term(t) for t in ['Landing Probability','Standard Error','Average Investment Efficiency']), unsafe_allow_html=True)
    st.write('Evaluate simulation convergence, uncertainty and ranking stability across random seeds.')
    with st.spinner('Preparing statistical analysis (first visit may take a moment)...'):
        convergence, confidence, stability = validation_data()
    for col,label,value in zip(st.columns(3),['Independent Runs','Turns per Run','Total Independent Turns'],['30','100,000','3,000,000']):
        col.metric(label,value,help=term_help(label))
    st.subheader('Convergence Analysis')
    conv = convergence.copy()
    conv['Probability (%)'] = conv['Landing Probability']*100
    chart(st, px.line(conv,x='Sample Size',y='Probability (%)',color='Space',markers=True,log_x=True,title='Landing probability versus simulation size'), 'See whether landing estimates settle as more turns are simulated.', use_container_width=True, theme=None)
    st.caption('Convergence runs use the same seed, so they are not independent replicates.')
    st.subheader('95% Confidence Intervals')
    ci = confidence.copy().sort_values('Mean Probability',ascending=False)
    if 'Board Index' not in ci.columns:
        st.error('Confidence data is missing Board Index. Update validation.py and clear the Streamlit cache.')
        st.stop()
    ci['Label'] = ci['Board Index'].astype(str)+' · '+ci['Space']
    ci['Mean (%)'] = ci['Mean Probability']*100
    ci['Upper Error'] = (ci['Upper CI']-ci['Mean Probability'])*100
    ci['Lower Error'] = (ci['Mean Probability']-ci['Lower CI'])*100
    chart(st, px.scatter(ci,x='Label',y='Mean (%)',error_y='Upper Error',error_y_minus='Lower Error',title='Mean landing probabilities with 95% confidence intervals'), 'Shorter error bars indicate more precise estimates of average landing probability.', use_container_width=True, theme=None)
    st.caption('Pointwise t-intervals estimate uncertainty in mean probabilities across 30 runs; they are not simultaneous intervals or predictions for individual games.')
    with st.expander('Confidence Interval Data'):
        data_table(confidence.round(6),hide_index=True)
    st.subheader('Investment Ranking Stability')
    winner = stability.iloc[0]
    st.metric('Top-ranked color group',winner['Color Group'],f"{winner['Win Percentage']:.1f}% first-place finishes")
    rank = stability.copy()
    rank['Average Efficiency (%)'] = rank['Average Investment Efficiency']*100
    chart(st, px.bar(rank,x='Color Group',y='Average Efficiency (%)',color='Color Group',color_discrete_map=COLORS,title='Average best investment efficiency across independent runs').update_layout(showlegend=False), 'Compare the best investment efficiency of each group averaged across 30 runs.', use_container_width=True, theme=None)
    data_table(stability.round(4),hide_index=True)
    st.caption('These rankings compare each group at its most efficient development level, not complete optimized portfolios.')
    st.download_button('Download Stability Data',stability.to_csv(index=False),'strategy_stability.csv','text/csv')

elif page == 'About Me':
    st.header('About me')
    photo_dir = Path(__file__).resolve().parent / 'assets'

    def personal_photo(filename, caption, width=300):
        path = photo_dir / filename
        if path.is_file():
            encoded = base64.b64encode(path.read_bytes()).decode('ascii')
            st.markdown(
                f'<figure style="margin:12px auto 20px;text-align:center;max-width:{width}px;width:100%;">'
                f'<img src="data:image/jpeg;base64,{encoded}" alt="{escape(caption, quote=True)}" '
                f'style="display:block;width:100%;height:auto;max-height:240px;object-fit:contain;margin:0 auto;">'
                f'<figcaption style="color:#151915;font-family:Roboto Condensed,sans-serif;font-size:16px;line-height:1.35;margin-top:8px;text-align:center;">{escape(caption)}</figcaption></figure>',
                unsafe_allow_html=True,
            )
        else:
            st.markdown(f'<p style="text-align:center;color:#151915;">{escape(caption)} (Photo unavailable)</p>', unsafe_allow_html=True)

    st.subheader('Hi, I’m Nupur Khandelwal')
    st.markdown('I’m a **computer science student at Columbia University** interested in **software engineering, data science** and using math and logic to solve interesting problems. My background as a **captain in high school robotics (FRC 4450)** sparked my interest in **decision science** (how individuals and organizations make practical decisions under uncertainty!).')
    _, robotics_col, campus_col, _ = st.columns([1, 1.5, 1.5, 1], gap='small')
    with robotics_col:
        personal_photo('robotics.jpg', 'My robotics team after PNW championships in my senior year!', width=330)
    with campus_col:
        personal_photo('columbia.jpg', 'A very picturesque Columbia University sunset', width=180)

    st.subheader('Why Monopoly?')
    st.markdown('Over the pandemic, my dad and I probably played **over 500 games of Monopoly**. At just 12 years old, I wasn’t ever able to defeat my dad, who had years of real-life experience managing risks. That is, until I started doing my own research about Monopoly on YouTube, which led me to many Monopoly Tips & Tricks videos, as well as **college-level game theory tutorials** that went way over my head. Once I started applying what I learned, **I immediately improved**.')
    st.markdown('This **simulation and advisor tool** is something I wish I had when I was losing to my dad for the hundredth time. It combines the basics of what I learned back in middle school with knowledge from **AP Statistics in high school**, programming knowledge from my whole life, and my recently acquired **data science and analytical skills** to help users find **better development strategies** and make more informed investments in every high-stakes family game of Monopoly.')
    _, childhood_col, monopoly_col, _ = st.columns([1, 1.5, 1.5, 1], gap='small')
    with childhood_col:
        personal_photo('dad.jpg', 'My dad and I before the Monopoly rivalry', width=300)
    with monopoly_col:
        personal_photo('monopoly_family.jpg', 'My dad’s smug face as he wins yet again', width=300)

    st.subheader('What I learned')
    st.markdown('Despite having coded my entire life (from block coding little stories in **Scratch** to making multi-class architecture for **custom Java board games**), I’ve **never designed or launched a website** before this project. I learned how to use **Streamlit in Python**, how to improve **UI/UX**, and how to **separate the front end from the back end**. Using **AI assistance** during development taught me how to prompt with more detail and think through major architecture and features before turning to ChatGPT.')
    st.markdown('I also explored **dynamic programming and memoized search** (breaking complex problems into smaller subproblems and storing results for efficiency). The portfolio optimizer uses dynamic programming instead of explicitly enumerating **5.76 million possible portfolios**, while the **Live Game Advisor uses memoized search** to find **legal construction sequences** without repeatedly solving the same subproblems.')
    st.markdown('I continued working with **NumPy, Matplotlib, pandas, pytest** and other Python libraries. This is the **most technical project I’ve made**, and I’m happy to put my junior year AP Statistics knowledge to good use!')
    st.subheader('Reach Out')
    st.markdown('If you have any questions about the project, or want to chat, you can email me at **[nk3302@columbia.edu](mailto:nk3302@columbia.edu)**.')
    st.markdown('[GitHub](https://github.com/nupur-khandelwal) · [LinkedIn](https://linkedin.com/in/nupur-khandelwal-columbia-cs) · [Project source code](https://github.com/nupur-khandelwal/monopoly_moneyball)')
    st.button('Try the Live Game Advisor →', key='about_advisor', on_click=navigate, args=('Live Game Advisor',), type='primary')

elif page == 'Methodology':
    st.header('Methodology')
    st.subheader('1. Monte Carlo Simulation')
    st.write('Simulate dice rolls, movement, doubles, jail and simplified movement cards. Estimate landing probabilities from recorded board landings.')
    st.latex(r'\hat p_i = \frac{N_i}{\sum_j N_j}')
    st.subheader('2. Expected Rental Income')
    st.latex(r'E[R]=\sum_i \hat p_i r_i')
    st.write('Multiply each property’s landing probability by its rent at the selected development level.')
    st.latex(r'\mathrm{Efficiency}=\frac{E[R]}{\mathrm{Investment}}')
    st.subheader('3. Multidimensional Dynamic Programming')
    st.write('Choose one of seven options per color group: skip, undeveloped monopoly, one through four houses, or hotels. The dynamic program stores the best expected rent for each feasible combination of capital, houses and hotels.')
    st.latex(r'\max \sum_g R_g(s_g)')
    st.latex(r'\sum_g C_g(s_g)\le B,\quad \sum_g H_g(s_g)\le H,\quad \sum_g T_g(s_g)\le T')
    st.subheader('4. Statistical Validation')
    st.write('Use convergence analysis and 30 independently seeded runs to measure sampling variability and investment ranking stability.')
    st.latex(r'\bar p\ \pm\ t_{0.975,29}\frac{s}{\sqrt{30}}')
    st.subheader('5. Live Game Advisor')
    st.write('Memoized search explores legal building purchases from the current ownership and development state. Each move respects even building, available bank inventory and spendable cash. The objective is incremental expected rent.')
    st.subheader('Assumptions and Limitations')
    st.markdown('''- In the original Portfolio Optimizer, complete color groups are acquired at listed prices and developed equally.
- Undeveloped monopolies receive double base rent.
- The original Portfolio Optimizer uses final inventory; the Live Game Advisor checks each construction move.
- Chance and Community Chest use simplified card models.
- Railroads and utilities are not investment candidates.
- The Live Game Advisor assumes all owned properties are unmortgaged and uses actual player ownership. Trades, bankruptcy and opponent-specific movement are not modeled.
- Expected rent is per recorded board landing, not per turn or realized profit.
- Results are optimal only within the modeled strategies and constraints.''')

