import pytest
import pandas as pd
from analysis import (analyze_properties, analyze_color_groups, calculate_group_investment, compare_development_levels, calculate_marginal_efficiency, generate_all_strategies, compare_color_group_strategies, optimize_budget)
from property_data import properties
from board_data import board_names

@pytest.fixture
def counts(): return [1]*40

def test_property_data():
    assert len(properties)==22
    assert len({p['color_group'] for p in properties.values()})==8
    for i,p in properties.items():
        assert p['name']==board_names[i]
        assert p['rent_schedule'][0]==p['rent']
        assert len(p['rent_schedule'])==6
        assert p['price']>0 and p['house_cost']>0
        assert all(a<b for a,b in zip(p['rent_schedule'],p['rent_schedule'][1:]))

def test_individual_properties(counts):
    df=analyze_properties(counts)
    assert len(df)==22
    assert df['Rent Efficiency'].is_monotonic_decreasing
    for _,r in df.iterrows():
        assert r['Landing Probability']==pytest.approx(.025)
        assert r['Expected Rent']==pytest.approx(r['Rent']/40)
        assert r['Rent Efficiency']==pytest.approx(r['Rent']/40/r['Price'])
    g=analyze_color_groups(df)
    assert len(g)==8
    assert g['Price'].sum()==df['Price'].sum()
    assert g['Expected Rent'].sum()==pytest.approx(df['Expected Rent'].sum())

@pytest.mark.parametrize('level,rent',[(0,12),(1,30),(2,90),(3,270),(4,480),(5,700)])
def test_brown_manual(counts,level,rent):
    r=calculate_group_investment(properties,'Brown',level,counts)
    assert r['purchase_cost']==120
    assert r['development_cost']==100*level
    assert r['total_investment']==120+100*level
    assert r['total_rent']==rent
    assert r['expected_rent']==pytest.approx(rent/40)
    assert r['investment_efficiency']==pytest.approx(rent/40/(120+100*level))

@pytest.mark.parametrize('level',[-1,6,1.5,True,'2'])
def test_invalid_level(counts,level):
    with pytest.raises(ValueError): calculate_group_investment(properties,'Brown',level,counts)

def test_invalid_group_and_empty_counts(counts):
    with pytest.raises(ValueError): calculate_group_investment(properties,'Invalid',0,counts)
    with pytest.raises(ValueError): calculate_group_investment(properties,'Brown',0,[0]*40)

def test_marginal(counts):
    df=calculate_marginal_efficiency(compare_development_levels(properties,'Brown',counts))
    assert list(df['Houses'])==list(range(6))
    assert pd.isna(df.iloc[0]['Marginal Efficiency'])
    assert list(df['Additional Investment'].iloc[1:])==[100]*5
    assert df.iloc[1]['Marginal Efficiency']==pytest.approx((30-12)/40/100)

def test_all_strategies(counts):
    df=generate_all_strategies(properties,counts)
    assert len(df)==48
    assert not df.duplicated(['Color Group','Houses']).any()
    best=compare_color_group_strategies(properties,counts)
    assert len(best)==8
    for _,r in best.iterrows():
        assert r['Investment Efficiency']==pytest.approx(df[df['Color Group']==r['Color Group']]['Investment Efficiency'].max())
    assert optimize_budget(df,0).empty
    affordable=optimize_budget(df,500)
    assert (affordable['Total Investment']<=500).all()
    assert affordable['Expected Rent'].is_monotonic_decreasing
    with pytest.raises(ValueError): optimize_budget(df,-1)
