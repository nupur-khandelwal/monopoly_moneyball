import math
import pytest
import pandas as pd
from validation import (analyze_convergence, run_independent_simulations, calculate_confidence_intervals, analyze_strategy_stability, summarize_strategy_stability)

@pytest.fixture(scope='module')
def runs(): return run_independent_simulations(30,1000)

def test_convergence():
    df=analyze_convergence([100,1000])
    assert len(df)==10
    assert (df.groupby('Sample Size').size()==5).all()
    assert df['Landing Probability'].between(0,1).all()

def test_independent_runs(runs):
    assert len(runs)==1200
    assert runs['Seed'].nunique()==30
    assert not runs.duplicated(['Run','Board Index']).any()
    for _,g in runs.groupby('Run'):
        assert set(g['Board Index'])==set(range(40))
        assert g['Landing Probability'].sum()==pytest.approx(1)
        assert g['Landing Probability'].between(0,1).all()
    pd.testing.assert_frame_equal(runs,run_independent_simulations(30,1000))

def test_confidence(runs):
    ci=calculate_confidence_intervals(runs)
    assert len(ci)==40
    assert set(ci['Board Index'])==set(range(40))
    assert ci['Mean Probability'].sum()==pytest.approx(1)
    for _,r in ci.iterrows():
        p=runs[runs['Board Index']==r['Board Index']]['Landing Probability']
        assert r['Mean Probability']==pytest.approx(p.mean())
        assert r['Standard Deviation']==pytest.approx(p.std())
        margin=2.045*p.std()/math.sqrt(30)
        assert r['Margin of Error']==pytest.approx(margin)
        assert r['Lower CI']==pytest.approx(p.mean()-margin)
        assert r['Upper CI']==pytest.approx(p.mean()+margin)

def test_stability(runs):
    df=analyze_strategy_stability(runs)
    assert len(df)==240
    for _,g in df.groupby('Run'):
        assert set(g['Rank'])==set(range(1,9))
        assert g['Color Group'].nunique()==8
        assert g.sort_values('Rank')['Investment Efficiency'].is_monotonic_decreasing
    summary=summarize_strategy_stability(df)
    assert len(summary)==8
    assert summary['First Place Finishes'].sum()==30
    assert summary['Win Percentage'].sum()==pytest.approx(100)
    for _,r in summary.iterrows():
        g=df[df['Color Group']==r['Color Group']]
        assert r['Average Rank']==pytest.approx(g['Rank'].mean())
        assert r['Best Rank']==g['Rank'].min()
        assert r['Worst Rank']==g['Rank'].max()
        assert r['Win Percentage']==pytest.approx((g['Rank']==1).mean()*100)
