import pytest
from game_advisor import identify_monopolies, calculate_rent, optimize_development
from property_data import properties

BROWN=[1,3]; BLUE=[6,8,9]; ORANGE=[16,18,19]
COUNTS=[1]*40

def solve(owned=BROWN, dev=None, cash=500, houses=32, hotels=12, reserve=0, mortgages=None, counts=COUNTS):
    return optimize_development(owned,dev or {},counts,cash,reserve,houses,hotels,mortgages)

@pytest.mark.parametrize('owned,expected', [([],[]),([1],[]),(BROWN,['Brown']),(BLUE,['Light Blue']),(BROWN+ORANGE,['Brown','Orange']),([39],[]),(list(properties),list(dict.fromkeys(p['color_group'] for p in properties.values())))])
def test_monopolies(owned,expected):
    assert set(identify_monopolies(owned))==set(expected)

@pytest.mark.parametrize('level',range(6))
def test_rent(level):
    assert calculate_rent(1,level,True)==(4 if level==0 else properties[1]['rent_schedule'][level])

def test_base_rent():
    assert calculate_rent(1,0)==2

@pytest.mark.parametrize('kwargs',[dict(owned=[]),dict(owned=[39]),dict(cash=0),dict(cash=49),dict(cash=100,reserve=100),dict(cash=100,reserve=200),dict(houses=0),dict(mortgages=[1]),dict(dev={1:5,3:5},hotels=10)])
def test_no_moves(kwargs):
    r=solve(**kwargs)
    assert not r['recommendations'] and r['total_spent']==0
    assert r['expected_rent_gain']==0

@pytest.mark.parametrize('kwargs',[dict(cash=-1),dict(reserve=-1),dict(houses=-1),dict(houses=33),dict(hotels=-1),dict(hotels=13),dict(owned=[0]),dict(mortgages=[39]),dict(dev={39:1}),dict(dev={1:-1}),dict(dev={1:6}),dict(dev={1:1.5}),dict(owned=[1],dev={1:1}),dict(dev={1:2},houses=30),dict(dev={1:1,3:1},mortgages=[1],houses=30),dict(dev={1:1,3:1}),dict(dev={1:5,3:5}),dict(counts=[1]*39),dict(counts=[0]*40),dict(counts=[-1]+[1]*39)])
def test_invalid(kwargs):
    with pytest.raises(ValueError): solve(**kwargs)

def test_mortgage_rent():
    r=solve(mortgages=[1]); assert r['current_expected_rent']==pytest.approx(8/40)
    assert not r['eligible_groups']

def test_hotel_returns_houses():
    r=solve(dev={1:4,3:4},cash=50,houses=0,hotels=1)
    assert r['remaining_houses']==4 and r['remaining_hotels']==0
    assert len(r['recommendations'])==1

def test_no_hotels():
    assert not solve(dev={1:4,3:4},houses=24,hotels=0)['recommendations']

def test_hotel_unlocks_other_group():
    r=solve(owned=BROWN+BLUE,dev={1:4,3:4},cash=250,houses=0,hotels=1)
    assert r['recommendations'][0]['to_level']==5
    assert any(m['property_index'] in BLUE for m in r['recommendations'])

def replay(r,owned,dev,cash,houses,hotels,reserve):
    state={i:dev.get(i,0) for i in owned}
    for m in r['recommendations']:
        i=m['property_index']; old=state[i]; group=properties[i]['color_group']
        members=[j for j in properties if properties[j]['color_group']==group]
        assert set(members)<=set(owned)
        assert old==m['from_level'] and m['to_level']==old+1
        assert old==min(state[j] for j in members)
        state[i]+=1; cash-=properties[i]['house_cost']
        if old==4: hotels-=1; houses+=4
        else: houses-=1
        assert min(houses,hotels)>=0 and cash>=reserve
        assert (cash,houses,hotels)==(m['cash_remaining'],m['houses_remaining'],m['hotels_remaining'])
    assert state==r['final_development']
    assert (cash,houses,hotels)==(r['remaining_cash'],r['remaining_houses'],r['remaining_hotels'])
    assert r['final_expected_rent']-r['current_expected_rent']==pytest.approx(r['expected_rent_gain'])

# Independent exhaustive construction-order enumeration (small cases only).
def brute(owned,dev,cash,houses,hotels,counts):
    state={i:dev.get(i,0) for i in owned}; total=sum(counts)
    def value(s):
        return sum(counts[i]/total*(properties[i]['rent']*2 if s[i]==0 else properties[i]['rent_schedule'][s[i]]) for i in owned)
    def visit(s,b,h,t):
        best=value(s)
        for i in owned:
            level=s[i]; cost=properties[i]['house_cost']; group=properties[i]['color_group']
            if level==5 or cost>b or (level<4 and h==0) or (level==4 and t==0): continue
            nxt=dict(s); nxt[i]+=1
            levels=[nxt[j] for j in owned if properties[j]['color_group']==group]
            if max(levels)-min(levels)>1: continue
            best=max(best,visit(nxt,b-cost,h+(4 if level==4 else -1),t-(level==4)))
        return best
    return visit(state,cash,houses,hotels)-value(state)

@pytest.mark.parametrize('owned,dev,cash,houses,hotels,reserve',[(BROWN,{},150,32,12,0),(BROWN,{},250,2,12,0),(BROWN,{1:3,3:3},200,2,1,0),(BROWN+BLUE,{},200,32,12,50),(BROWN+BLUE,{1:4,3:4},200,0,1,0),(ORANGE,{},300,32,12,0),(ORANGE,{16:2,18:1,19:1},300,20,12,100)])
def test_optimality(owned,dev,cash,houses,hotels,reserve):
    counts=list(range(1,41))
    r=solve(owned,dev,cash,houses,hotels,reserve,counts=counts)
    replay(r,owned,dev,cash,houses,hotels,reserve)
    assert r['expected_rent_gain']==pytest.approx(brute(owned,dev,cash-reserve,houses,hotels,counts))
