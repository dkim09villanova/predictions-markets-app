from decimal import Decimal as D
import pytest
from tracker import trade


def test_slide_example():
    order = trade(12.5, 87, 100, .77, .80)
    assert (order.yes_price, order.no_price) == (D('.125'), D('.87'))
    assert order.purchase == D('99.50')
    assert order.fees == D('1.57')
    assert order.cost == D('101.07')
    assert order.gross_gap == D('.50')
    assert [r.profit for r in order.outcomes(False)] == [D('-1.07')]*2
    assert [r.payout for r in order.outcomes(True)] == [100,100,200,0]
    assert [r.profit for r in order.outcomes(True)] == list(map(D,['-1.07','-1.07','98.93','-101.07']))


@pytest.mark.parametrize('fees,expected', [(0,'.50'),(.50,'0'),(.51,'-.01')])
def test_fee_threshold(fees, expected):
    assert trade(12.5,87,100,fees,0).outcomes(False)[0].profit == D(expected)


@pytest.mark.parametrize('args', [(-1,50,1,0,0),(101,50,1,0,0),(50,101,1,0,0),(50,50,0,0,0),(50,50,1.5,0,0),(50,50,1,-1,0),(50,50,1,0,-1),('NaN',50,1,0,0)])
def test_invalid(args):
    with pytest.raises(ValueError):
        trade(*args)


def test_endpoint_scaling_and_subcent():
    assert trade(0,100,7,1,2).cost == 10
    assert trade(12.5,87,1,0,0).outcomes(False)[0].profit == D('0.005')


def test_second_leg_break_even():
    # 100 payout minus 12.50 for YES and 1.57 in fees leaves 85.93 for 100 NOs.
    assert trade(12.5,87,100,.77,.80).break_even_no_ask == D('85.93')
    assert trade(12.5,85.93,100,.77,.80).outcomes(False)[0].profit == 0
    assert trade(100,0,1,1,0).break_even_no_ask == -100
