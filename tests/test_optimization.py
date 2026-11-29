from itertools import product
import pytest
from analysis import generate_all_strategies
from optimization import prepare_strategies,optimize_portfolio
from property_data import properties

@pytest.fixture(scope='module')
def grouped(): return prepare_strategies(generate_all_strategies(properties,[1]*40),properties)

def test_preparation(grouped):
    assert len(grouped)==8
    for name,options in grouped.items():
        n=sum(p['color_group']==name for p in properties.values())
        assert len(options)==7
        assert {s['houses'] for s in options}=={None,0,1,2,3,4,5}
        for s in options:
            level=s['houses']
            assert s['houses_required']==(n*level if level in range(1,5) else 0)
            assert s['hotels_required']==(n if level==5 else 0)
            if level is None: assert s['cost']==s['rent']==0

def brute_force(grouped,budget,houses,hotels):
    best=0
    for combo in product(*grouped.values()):
        if sum(s['cost'] for s in combo)<=budget and sum(s['houses_required'] for s in combo)<=houses and sum(s['hotels_required'] for s in combo)<=hotels:
            best=max(best,sum(s['rent'] for s in combo))
    return best

@pytest.mark.parametrize('budget,houses,hotels',[(0,32,12),(119,32,12),(120,0,0),(500,4,0),(1000,0,3),(3000,6,3),(3000,32,0),(3000,32,12),(20000,32,12)])
def test_brute_force(grouped,budget,houses,hotels):
    small={k:grouped[k] for k in ['Brown','Orange','Light Blue','Dark Blue']}
    dp=optimize_portfolio(small,budget,houses,hotels)
    assert max(s['rent'] for s in dp.values())==pytest.approx(brute_force(small,budget,houses,hotels))

@pytest.mark.parametrize('budget,houses,hotels',[(0,32,12),(3000,0,0),(3000,6,3),(3000,32,12),(20000,32,12)])
def test_full_portfolio_constraints(grouped,budget,houses,hotels):
    dp=optimize_portfolio(grouped,budget,houses,hotels)
    assert (0,0,0) in dp
    for (c,h,t),s in dp.items():
        assert 0<=c<=budget and 0<=h<=houses and 0<=t<=hotels
        p=s['portfolio']
        assert len({x['color_group'] for x in p})==len(p)
        assert sum(x['cost'] for x in p)==c
        assert sum(x['houses_required'] for x in p)==h
        assert sum(x['hotels_required'] for x in p)==t
        assert sum(x['rent'] for x in p)==pytest.approx(s['rent'])
        for x in p:
            assert {k:v for k,v in x.items() if k!='color_group'} in grouped[x['color_group']]

def test_empty_groups():
    assert optimize_portfolio({},100)=={(0,0,0):{'rent':0.0,'portfolio':[]}}

@pytest.mark.parametrize('b,h,t',[(-1,32,12),(100,-1,12),(100,32,-1)])
def test_negative_constraints(grouped,b,h,t):
    with pytest.raises(ValueError): optimize_portfolio(grouped,b,h,t)

def test_state_collision():
    skip=dict(cost=0,rent=0,houses=None,houses_required=0,hotels_required=0)
    a=dict(cost=100,rent=2,houses=0,houses_required=0,hotels_required=0)
    b=dict(a,rent=5)
    dp=optimize_portfolio({'A':[skip,a],'B':[skip,b]},100)
    assert dp[(100,0,0)]['rent']==5
    assert dp[(100,0,0)]['portfolio'][0]['color_group']=='B'
