"""Runs the real page with Streamlit's AppTest and reads the numbers off the screen.

Expected values come from the deck (slide 8), verification.xlsx and the hand calculations named
in test_tracker.py. Widgets are found by their keys, so moving them does not break the tests.
"""
from pathlib import Path
from streamlit.testing.v1 import AppTest

APP = str(Path(__file__).resolve().parents[1] / 'app.py')
MISMATCH = 'Contracts may resolve differently'


def start():
    app = AppTest.from_file(APP, default_timeout=30).run()
    assert not app.exception
    return app


def test_demo_in_streamlit():
    app = start()
    # 1. Defaults (deck slide 8): 12.5% and 87%; $99.50 + $1.57 = $101.07; one $100 payout: -$1.07.
    assert [m.value for m in app.metric] == ['12.50%', '87.00%', '−$1.07', '$99.50', '$1.57', '$101.07']
    assert app.text[0].value == 'Fees: YES order $0.77 + NO order $0.80 (fee rule at 7.00% and 7.00%).'
    assert app.text[1].value == 'Maximum total fees to break even when one leg pays: $0.50.'
    assert len(app.table[0].value) == 2 and len(app.warning) == 1
    assert app.markdown[1].value == 'Coverage: at least one leg pays in every displayed outcome.'
    assert 'up to 85.88¢' in app.expander[0].markdown[0].value
    assert 'gives 85.93¢' in app.expander[0].caption[0].value
    # 2. No fees: the 0.5-cent gap on 100 pairs is +$0.50 (identity: profit = $0.50 - fees).
    app.number_input(key='yes_rate').set_value(0.0)
    app.number_input(key='no_rate').set_value(0.0).run()
    assert app.metric[2].value == '$0.50' and len(app.success) == 1
    # 3. Fees back; at 85.88c the rule's fees are $0.77 + $0.85 and the pair breaks even.
    app.number_input(key='yes_rate').set_value(7.0)
    app.number_input(key='no_rate').set_value(7.0)
    app.number_input(key='no_ask').set_value(85.88).run()
    assert app.metric[2].value == '$0.00' and len(app.info) == 1
    assert app.metric[4].value == '$1.62'
    # 4. NO back at 87c; contracts may resolve differently: +$98.93 and -$101.07 rows appear.
    app.number_input(key='no_ask').set_value(87.0)
    app.radio(key='settlement').set_value(MISMATCH).run()
    assert app.metric[2].value == '−$101.07'
    assert list(app.table[0].value['Total payout']) == ['$100.00', '$100.00', '$200.00', '$0.00']
    assert list(app.table[0].value['Net profit']) == ['−$1.07', '−$1.07', '$98.93', '−$101.07']
    assert app.markdown[1].value == 'Coverage: when A resolves NO and B resolves YES, both positions expire worthless.'
    assert not app.exception


def test_fees_follow_quantity():
    # Hand calculation (critic review): 1,000 contracts pay fees of $7.66 + $7.92, so -$10.58.
    app = start()
    app.number_input(key='contracts').set_value(1000).run()
    assert app.metric[2].value == '−$10.58' and app.metric[4].value == '$15.58'
    assert len(app.success) == 0 and len(app.warning) == 1


def test_entered_fees_stay_fixed():
    # The guide's original fixed-fee mode, with the slide-8 fees typed in.
    app = start()
    app.radio(key='fee_mode').set_value("Enter each order's total fee").run()
    assert app.metric[2].value == '−$1.07'
    assert 'approximately 85.93¢' in app.expander[0].markdown[0].value
    app.number_input(key='no_ask').set_value(85.93).run()
    assert app.metric[2].value == '$0.00' and len(app.info) == 1
    # A fee typed as 0.765 shows as 0.77 in the sidebar, so 0.77 is what the app uses.
    app.number_input(key='no_ask').set_value(87.0)
    app.number_input(key='yes_fee').set_value(0.765).run()
    assert app.metric[4].value == '$1.57'
    assert not app.exception


def test_no_break_even_message():
    # Limiting case from test_tracker.py: a 100c YES plus a $1 fee already costs more than the
    # single $1 payout. Hand calculation: 100 x (100c + 87c) = $187, $87 more than one payout.
    app = start()
    app.radio(key='fee_mode').set_value("Enter each order's total fee").run()
    app.number_input(key='yes_ask').set_value(100.0)
    app.number_input(key='yes_fee').set_value(1.0).run()
    assert app.text[1].value == 'Entry already costs $87.00 more than a single winning payout, before fees.'
    assert app.expander[0].markdown[0].value.startswith('Even a free NO contract cannot offset')
    assert not app.exception
