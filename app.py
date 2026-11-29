import random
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

# Visual identity: charcoal, emerald and classic property colors.
st.markdown("""<style>
:root {color-scheme: dark;}
.stApp, [data-testid="stHeader"] {background:#101820; color:#e8f0f2;}
[data-testid="stSidebar"] {background:#17232c; border-right:1px solid #30434b;}
[data-testid="stSidebar"] * {color:#e8f0f2;}
[data-testid="stMainBlockContainer"] {max-width:1500px; padding-top:2.6rem;}
[data-testid="stMetric"] {background:#18262f; border:1px solid #30434b; border-radius:12px; padding:15px;}
[data-testid="stMetricValue"] {color:#79e5b5; font-size:1.8rem;}
[data-testid="stMetricLabel"] {color:#c4d4dc;}
.stApp h1,.stApp h2,.stApp h3 {color:#eef5f6; letter-spacing:-.025em;}
.stApp p,.stApp label {color:#d6e2e7;}
[data-testid="stCaptionContainer"] p {color:#a7bac5;}
[data-testid="stRadio"] [role="radiogroup"] {gap:1rem; flex-wrap:wrap;}
[data-testid="stRadio"] label {background:#18262f; border:1px solid #30434b; border-radius:8px; padding:7px 12px;}
[data-testid="stRadio"] label:has(input:checked) {border-color:#64d9a6; background:#183b35;}
[data-testid="stExpander"] {border-color:#30434b;}
.mm-hero {background:linear-gradient(110deg,#183b35,#18262f); border:1px solid #36554e; border-radius:16px; padding:24px 28px; margin-bottom:16px;}
.mm-kicker {color:#79e5b5; font-size:12px; font-weight:700; letter-spacing:2px;}
.mm-title {font-size:36px; font-weight:800; color:#f1f7f5; line-height:1.2; margin:8px 0;}
.mm-sub {color:#c4d4dc; font-size:15px;}
.mm-card {background:#18262f; border:1px solid #40535c; border-radius:10px; overflow:hidden; margin-bottom:12px; color:#edf5f5;}
.mm-card-body {padding:14px;}
.mm-properties {font-size:12px; color:#b8cbd2; min-height:44px;}
.mm-dev {font-size:13px; font-weight:700; margin:8px 0; color:#79e5b5;}
.mm-numbers {display:grid; grid-template-columns:1fr 1fr; gap:8px; margin:10px 0;}
.mm-numbers small,.mm-foot {color:#b8cbd2; font-size:11px;}
.mm-numbers b {display:block; font-size:20px; color:#f1f7f5;}
.mm-foot {border-top:1px solid #40535c; padding-top:9px;}
</style>""", unsafe_allow_html=True)

# Use the same chart styling throughout the dashboard.
import plotly.io as pio
pio.templates['moneyball'] = go.layout.Template(layout=dict(
    paper_bgcolor='#101820', plot_bgcolor='#18262f',
    font=dict(color='#d6e2e7', size=13),
    title=dict(font=dict(size=18, color='#eef5f6')),
    xaxis=dict(gridcolor='#30434b'), yaxis=dict(gridcolor='#30434b'),
    colorway=['#64d9a6','#82b9e8','#f4b860','#d98bb9','#a5a0ed'],
    margin=dict(l=25,r=25,t=65,b=35)))
pio.templates.default = 'plotly_dark+moneyball'

COLORS = dict(zip(['Brown','Light Blue','Pink','Orange','Red','Yellow','Green','Dark Blue'],
                  ['#955436','#AAE0FA','#D93A96','#F7941D','#ED1B24','#FEF200','#1FB25A','#0072BB']))

def development(n):
    return 'Hotel' if n == 5 else 'Undeveloped' if n == 0 else f'{n} house(s)'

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
def solve_advisor(owned, current, counts, cash, reserve, bank_h, bank_t, mortgaged):
    return optimize_development(owned, current, counts, cash, reserve, bank_h, bank_t, mortgaged)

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
            info += f"<br>Price: ${prop['price']}<br>Base rent: ${prop['rent']}"
        hover[y][x] = info
    fig = go.Figure(go.Heatmap(z=z, text=labels, customdata=hover,
        texttemplate='%{text}', textfont=dict(size=10), hovertemplate='%{customdata}<extra></extra>',
        hoverongaps=False, colorscale='Greens', zmin=0, xgap=2, ygap=2,
        colorbar=dict(title='Landing %')))
    fig.add_annotation(x=5,y=5,text='<b>MONOPOLY<br>MONEYBALL</b><br>Landing probability heatmap',showarrow=False,font=dict(size=25))
    fig.update_xaxes(visible=False,range=[-.5,10.5],constrain='domain')
    fig.update_yaxes(visible=False,range=[-.5,10.5],scaleanchor='x',scaleratio=1)
    fig.update_layout(height=720,margin=dict(l=10,r=10,t=10,b=10))
    return fig

sim, strategies, grouped = load_data()
counts = sim['landing_counts']
board = pd.DataFrame({'Board Index':range(40),'Space':board_names,'Landings':counts})
board['Probability (%)'] = board['Landings']/sum(counts)*100
board['Label'] = board['Board Index'].astype(str)+' · '+board['Space']


st.markdown("""
<div class="mm-hero">
<div class="mm-title">Monopoly Moneyball</div>
<div class="mm-sub">Data-driven property investment · 100,000 simulated turns · 22 properties · 48 development strategies</div>
<div style="margin-top:18px;padding-top:14px;border-top:1px solid #36554e;">
<div style="font-size:17px;font-weight:600;color:#f1f7f5;">Developed by Nupur Khandelwal</div>
<div style="font-size:14px;color:#c4d4dc;margin-top:4px;">Computer Science Freshman at Columbia University</div>
<div style="margin-top:10px;font-size:14px;">
<a href="https://github.com/nupur-khandelwal" target="_blank" style="color:#79e5b5;text-decoration:none;font-weight:600;">GitHub ↗</a>
<span style="color:#94a3b8;margin:0 10px;">|</span>
<a href="https://linkedin.com/in/nupur-khandelwal-columbia-cs" target="_blank" style="color:#79e5b5;text-decoration:none;font-weight:600;">LinkedIn ↗</a>
</div>
</div>
</div>
""", unsafe_allow_html=True)

page = st.radio('Explore Moneyball', ['Live Game Advisor','Portfolio Optimizer','Board Analytics','Investment Analysis','Statistical Validation','Methodology'], horizontal=True, label_visibility='collapsed')
st.divider()

if page == 'Portfolio Optimizer':
    st.sidebar.header('Investment Parameters')
    budget = st.sidebar.number_input('Investment Budget ($)', min_value=0, max_value=20000, value=3000, step=10, key='budget')
    houses = st.sidebar.slider('Available Houses',0,32,32)
    hotels = st.sidebar.slider('Available Hotels',0,12,12)
    st.sidebar.caption('Maximize expected rental income subject to capital and final building inventory constraints.')

if page == 'Portfolio Optimizer':
    with st.spinner('Optimizing portfolio...'):
        (cost,h_used,t_used), state = solve(grouped,budget,houses,hotels)
    rent = state['rent']
    portfolio = state['portfolio']
    st.header('Optimal Investment Portfolio')
    for col,label,value in zip(st.columns(3),['Total Investment','Expected Rent / Landing','Remaining Budget'],[f'${cost:,}',f'${rent:,.2f}',f'${budget-cost:,}']):
        col.metric(label,value)
    for col,label,value in zip(st.columns(4),['Houses Used','Hotels Used','Color Groups','Investment Efficiency'],[f'{h_used}/{houses}',f'{t_used}/{hotels}',f'{len(portfolio)}/8',f'{100*rent/cost if cost else 0:.2f}%']):
        col.metric(label,value)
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
                col.markdown(f'''<div class="mm-card"><div style="background:{COLORS[name]};color:{fg};padding:10px;text-align:center;font-weight:800;letter-spacing:1px">{name.upper()}</div><div class="mm-card-body"><div class="mm-properties">{names}</div><div class="mm-dev">{dev}</div><div class="mm-numbers"><div><small>Investment</small><b>${r['cost']:,.0f}</b></div><div><small>Rent / landing</small><b>${r['rent']:,.2f}</b></div></div><div class="mm-foot">{share:.1f}% of portfolio rent<br>Houses: {r['houses_required']} · Hotels: {r['hotels_required']}</div></div></div>''', unsafe_allow_html=True)
        st.header('Portfolio Breakdown')
        a,b = st.columns(2)
        a.plotly_chart(px.pie(df,names='color_group',values='cost',color='color_group',color_discrete_map=COLORS,hole=.55,title='Capital allocation'),use_container_width=True, theme=None)
        b.plotly_chart(px.bar(df,x='color_group',y='rent',color='color_group',color_discrete_map=COLORS,title='Expected rent contribution',labels={'color_group':'Color group','rent':'Expected rent ($)'},text_auto='.2f').update_layout(showlegend=False),use_container_width=True, theme=None)
        st.plotly_chart(px.bar(df.sort_values('Efficiency (%)'),x='Efficiency (%)',y='color_group',color='color_group',color_discrete_map=COLORS,orientation='h',title='Investment efficiency',text_auto='.2f').update_layout(showlegend=False),use_container_width=True, theme=None)
        with st.expander('Detailed Investment Data'):
            display = df.copy()
            display['houses'] = display['houses'].map(development)
            display = display.rename(columns={'color_group':'Color Group','houses':'Development per Property','cost':'Investment ($)','rent':'Expected Rent / Landing ($)','houses_required':'Houses Used','hotels_required':'Hotels Used'})
            st.dataframe(display.round(3),hide_index=True)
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
    st.caption('Only colored properties are modeled. No trades, building sales or mortgage repayments.')
    a,b = st.columns(2)
    cash = a.number_input('Cash on hand ($)', 0, 100000, 1200, step=50, key='advisor_cash')
    reserve = b.number_input('Minimum cash reserve ($)', 0, 100000, 300, step=50, key='advisor_reserve')
    st.metric('Spendable cash', f'${max(0,cash-reserve):,}')
    st.subheader('1. Select properties you own')
    owned = []
    for start_group in range(0, len(COLORS), 4):
        for col, group in zip(st.columns(4), list(COLORS)[start_group:start_group+4]):
            fg = '#111' if group in ['Light Blue','Yellow','Orange','Green'] else '#fff'
            col.markdown(f'<div style="background:{COLORS[group]};color:{fg};padding:8px;border-radius:6px;font-weight:700">{group}</div>', unsafe_allow_html=True)
            for i,p in properties.items():
                if p['color_group'] == group and col.checkbox(p['name'], key=f'advisor_owned_{i}'):
                    owned.append(i)
    monopolies = identify_monopolies(owned)
    st.write('Complete monopolies: ' + (', '.join(monopolies) if monopolies else 'None'))
    mortgaged = st.multiselect('Mortgaged properties', owned, format_func=lambda i: properties[i]['name'], key='advisor_mortgages')
    st.subheader('2. Existing buildings')
    current = {}
    for group in monopolies:
        members = [i for i in owned if properties[i]['color_group'] == group]
        st.write(f'**{group}**')
        for col,i in zip(st.columns(len(members)), members):
            current[i] = col.selectbox(properties[i]['name'], list(range(6)), format_func=development, key=f'advisor_level_{i}')
    used_houses = sum(v for v in current.values() if v < 5)
    used_hotels = sum(v == 5 for v in current.values())
    st.subheader('3. Buildings still available at the bank')
    st.caption('Subtract buildings owned by opponents as well as your own. The defaults assume opponents own none.')
    if used_houses > 32 or used_hotels > 12:
        st.error('Your existing buildings exceed the total bank supply.')
        st.stop()
    a,b = st.columns(2)
    max_h, max_t = 32-used_houses, 12-used_hotels
    bank_h = a.number_input('Bank houses', 0, max_h, max_h, key=f'advisor_h_{max_h}')
    bank_t = b.number_input('Bank hotels', 0, max_t, max_t, key=f'advisor_t_{max_t}')
    eligible = [g for g in monopolies if not any(properties[i]['color_group']==g for i in mortgaged)]
    # Conservative workload bound until large-state performance is benchmarked.
    from math import prod
    state_bound = prod(1 + 5*(2**sum(properties[i]['color_group']==g for i in owned)-1) for g in eligible)
    if state_bound > 250000:
        st.warning('This game has too many eligible development states for the current online solver. Large portfolios are temporarily unsupported.')
    signature = (tuple(owned), tuple(sorted(current.items())), cash, reserve, bank_h, bank_t, tuple(sorted(mortgaged)))
    if st.button('Optimize development', type='primary', disabled=state_bound > 250000):
        st.session_state['advisor_run'] = signature
    if state_bound <= 250000 and st.session_state.get('advisor_run') == signature:
        try:
            with st.spinner('Searching legal construction sequences...'):
                result = solve_advisor(owned, current, counts, cash, reserve, bank_h, bank_t, mortgaged)
        except ValueError as exc:
            st.error(str(exc))
        else:
            st.subheader('Recommended investment')
            for col,label,value in zip(st.columns(4), ['Construction cost','Cash remaining','Expected rent / landing','Additional rent / landing'], [f"${result['total_spent']:,}",f"${result['remaining_cash']:,}",f"${result['final_expected_rent']:.2f}",f"${result['expected_rent_gain']:.2f}"]):
                col.metric(label,value)
            st.caption('Expected rent is averaged over recorded board landings; it is not guaranteed income or profit.')
            comparison = pd.DataFrame({'Scenario':['Before','After'], 'Expected rent ($)':[result['current_expected_rent'],result['final_expected_rent']]})
            st.plotly_chart(px.bar(comparison,x='Scenario',y='Expected rent ($)',text_auto='.2f',title='Expected rental income per landing'),use_container_width=True,theme=None)
            moves = result['recommendations']
            if not moves:
                st.info('No rent-improving legal building purchases found within your constraints.')
            else:
                st.subheader('Construction order')
                rows = [{'Step':j,'Property':m['property'],'From':development(m['from_level']),'To':development(m['to_level']),'Cost ($)':m['cost'],'Cash left ($)':m['cash_remaining'],'Bank houses':m['houses_remaining'],'Bank hotels':m['hotels_remaining']} for j,m in enumerate(moves,1)]
                df_moves = pd.DataFrame(rows)
                st.dataframe(df_moves,hide_index=True,use_container_width=True)
                st.download_button('Download construction plan',df_moves.to_csv(index=False),'development_plan.csv','text/csv')
            st.subheader('Final property development')
            for group in monopolies:
                st.markdown(f'**{group}**')
                members = [i for i in owned if properties[i]['color_group']==group]
                for col,i in zip(st.columns(len(members)),members):
                    col.metric(properties[i]['name'],development(result['final_development'][i]),f"Before: {development(current.get(i,0))}",delta_color='off')
            st.caption(f"States evaluated: {result['states_evaluated']:,} · Bank houses remaining: {result['remaining_houses']} · Bank hotels remaining: {result['remaining_hotels']}")

elif page == 'Board Analytics':
    st.header('Where do players land?')
    for col,label,value in zip(st.columns(4),['Simulated Turns','Dice Rolls','Recorded Landings','Jail Visits'],[sim['num_turns'],sim['total_rolls'],sum(counts),sim['jail_visits']]):
        col.metric(label,f'{value:,}')
    st.plotly_chart(board_chart(board),use_container_width=True, theme=None)
    st.caption('Hover over a square for its simulated probability and property details. Color intensity indicates recorded landing frequency.')
    fig = px.bar(board,x='Board Index',y='Probability (%)',title='Landing probability by board position')
    fig.add_hline(y=2.5,line_dash='dash',annotation_text='Uniform reference: 2.5%')
    st.plotly_chart(fig,use_container_width=True, theme=None)
    st.subheader('Most visited spaces')
    st.dataframe(board.drop(columns='Label').sort_values('Probability (%)',ascending=False).round(4),hide_index=True)
    st.download_button('Download Board Data',board.drop(columns='Label').to_csv(index=False),'board_probabilities.csv','text/csv')

elif page == 'Investment Analysis':
    st.header('Property Investment Analysis')
    prop = analyze_properties(counts).copy()
    prop['Efficiency (%)'] = prop['Rent Efficiency']*100
    st.plotly_chart(px.bar(prop.sort_values('Efficiency (%)'),x='Efficiency (%)',y='Property',color='Color Group',color_discrete_map=COLORS,orientation='h',title='Individual property efficiency (base rent)',height=650),use_container_width=True, theme=None)
    with st.expander('Individual Property Data'):
        st.dataframe(prop.round(4),hide_index=True)
    st.header('Development Strategy Explorer')
    group = st.selectbox('Choose a color group',list(COLORS))
    dev = calculate_marginal_efficiency(compare_development_levels(properties,group,counts)).sort_values('Houses').copy()
    dev['Development'] = dev['Houses'].map(development)
    dev['Efficiency (%)'] = dev['Investment Efficiency']*100
    dev['Marginal Efficiency (%)'] = dev['Marginal Efficiency']*100
    a,b = st.columns(2)
    a.plotly_chart(px.line(dev,x='Development',y='Expected Rent',markers=True,title='Expected rent by development',color_discrete_sequence=[COLORS[group]]),use_container_width=True, theme=None)
    b.plotly_chart(px.line(dev,x='Development',y='Efficiency (%)',markers=True,title='Investment efficiency',color_discrete_sequence=[COLORS[group]]),use_container_width=True, theme=None)
    st.plotly_chart(px.bar(dev.iloc[1:],x='Development',y='Marginal Efficiency (%)',title='Incremental rent per additional dollar invested',color_discrete_sequence=[COLORS[group]]),use_container_width=True, theme=None)
    st.caption('Marginal efficiency compares each development level with the preceding level. It is undefined for the initial purchase.')
    st.dataframe(dev.round(4),hide_index=True)
    st.header('Best Development Level by Color Group')
    best = strategies.loc[strategies.groupby('Color Group')['Investment Efficiency'].idxmax()].copy() if strategies.index.is_unique else strategies.sort_values('Investment Efficiency',ascending=False).drop_duplicates('Color Group').copy()
    best['Development'] = best['Houses'].map(development)
    best['Efficiency (%)'] = best['Investment Efficiency']*100
    st.plotly_chart(px.bar(best.sort_values('Efficiency (%)'),x='Efficiency (%)',y='Color Group',color='Color Group',color_discrete_map=COLORS,orientation='h',hover_data=['Development','Total Investment'],title='Best efficiency achievable within each group').update_layout(showlegend=False),use_container_width=True, theme=None)

elif page == 'Statistical Validation':
    st.header('Statistical Validation')
    st.write('Evaluate simulation convergence, uncertainty and ranking stability across random seeds.')
    with st.spinner('Preparing statistical analysis (first visit may take a moment)...'):
        convergence, confidence, stability = validation_data()
    for col,label,value in zip(st.columns(3),['Independent Runs','Turns per Run','Total Independent Turns'],['30','100,000','3,000,000']):
        col.metric(label,value)
    st.subheader('Convergence Analysis')
    conv = convergence.copy()
    conv['Probability (%)'] = conv['Landing Probability']*100
    st.plotly_chart(px.line(conv,x='Sample Size',y='Probability (%)',color='Space',markers=True,log_x=True,title='Landing probability versus simulation size'),use_container_width=True, theme=None)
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
    st.plotly_chart(px.scatter(ci,x='Label',y='Mean (%)',error_y='Upper Error',error_y_minus='Lower Error',title='Mean landing probabilities with 95% confidence intervals'),use_container_width=True, theme=None)
    st.caption('Pointwise t-intervals estimate uncertainty in mean probabilities across 30 runs; they are not simultaneous intervals or predictions for individual games.')
    with st.expander('Confidence Interval Data'):
        st.dataframe(confidence.round(6),hide_index=True)
    st.subheader('Investment Ranking Stability')
    winner = stability.iloc[0]
    st.metric('Top-ranked color group',winner['Color Group'],f"{winner['Win Percentage']:.1f}% first-place finishes")
    rank = stability.copy()
    rank['Average Efficiency (%)'] = rank['Average Investment Efficiency']*100
    st.plotly_chart(px.bar(rank,x='Color Group',y='Average Efficiency (%)',color='Color Group',color_discrete_map=COLORS,title='Average best investment efficiency across independent runs').update_layout(showlegend=False),use_container_width=True, theme=None)
    st.dataframe(stability.round(4),hide_index=True)
    st.caption('These rankings compare each group at its most efficient development level, not complete optimized portfolios.')
    st.download_button('Download Stability Data',stability.to_csv(index=False),'strategy_stability.csv','text/csv')

else:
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
- The Live Game Advisor excludes mortgaged groups from construction and uses actual player ownership. Trades, mortgage repayments, bankruptcy and opponent-specific movement are not modeled.
- Expected rent is per recorded board landing, not per turn or realized profit.
- Results are optimal only within the modeled strategies and constraints.''')

st.divider()
st.caption('MONOPOLY MONEYBALL  /  Independent educational project · Monte Carlo · Dynamic programming')
