import random
from unittest.mock import patch
import pytest
from board_simulator import simulate_monopoly, passed_go
from board_data import board_names
from card_data import chance_cards, community_chest_cards

@pytest.mark.parametrize('start,end,expected', [(39,0,True),(36,5,True),(5,12,False),(0,0,False)])
def test_passed_go(start,end,expected):
    assert passed_go(start,end) == expected

def test_board_and_decks():
    assert len(board_names)==40
    assert len(chance_cards)==len(community_chest_cards)==16

def test_zero_turns():
    r=simulate_monopoly(0)
    assert r['landing_counts']==[0]*40
    assert all(r[k]==0 for k in ['num_turns','total_rolls','jail_visits','times_passed_go','triple_doubles_jail'])

@pytest.mark.parametrize('seed',[1,422,999])
def test_simulation_invariants(seed):
    random.seed(seed)
    r=simulate_monopoly(10000)
    c=r['landing_counts']
    assert len(c)==40 and all(isinstance(x,int) and x>=0 for x in c)
    assert r['num_turns']==10000
    assert 10000<=r['total_rolls']<=30000
    assert 0<sum(c)<=r['total_rolls']
    assert c[30]==0
    assert 0<=r['triple_doubles_jail']<=r['jail_visits']<=c[10]
    assert sum(x/sum(c) for x in c)==pytest.approx(1)

def test_reproducibility():
    random.seed(422); a=simulate_monopoly(1000)
    random.seed(422); assert simulate_monopoly(1000)==a

def test_triple_doubles():
    with patch('board_simulator.random.randint',side_effect=[2,2,2,2,2,2]):
        r=simulate_monopoly(1)
    assert r['triple_doubles_jail']==r['jail_visits']==1
    assert r['landing_counts'][4]==r['landing_counts'][8]==r['landing_counts'][10]==1
    assert r['total_rolls']==3

@pytest.mark.parametrize('card,destination',[('Advance to GO',0),('Advance to Illinois Avenue',24),('Advance to Boardwalk',39),('Advance to St. Charles Place',11),('Advance to Reading Railroad',5),('Advance to Nearest Railroad',15),('Advance to Nearest Utility',12),('Go Back 3 Spaces',4),('No Movement',7),('Go to Jail',10)])
def test_chance_movement(card,destination):
    with patch('board_simulator.random.randint',side_effect=[3,4]), patch('board_simulator.random.choice',return_value=card):
        r=simulate_monopoly(1)
    assert r['landing_counts'][destination]==1
    assert sum(r['landing_counts'])==1
    assert r['jail_visits']==int(card=='Go to Jail')

def test_jail_release_on_third_attempt():
    with patch('board_simulator.random.randint',side_effect=[3,4,1,2,1,2,1,2]), patch('board_simulator.random.choice',return_value='Go to Jail'):
        r=simulate_monopoly(4)
    assert r['landing_counts'][10]==1
    assert r['landing_counts'][13]==1
    assert r['total_rolls']==4

def test_jail_release_on_doubles_no_extra_roll():
    with patch('board_simulator.random.randint',side_effect=[3,4,2,2]), patch('board_simulator.random.choice',return_value='Go to Jail'):
        r=simulate_monopoly(2)
    assert r['landing_counts'][14]==1
    assert r['total_rolls']==2
