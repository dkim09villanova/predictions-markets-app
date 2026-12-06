from pathlib import Path
from streamlit.testing.v1 import AppTest


def test_demo_in_streamlit():
    app = AppTest.from_file(str(Path(__file__).resolve().parents[1] / 'app.py'), default_timeout=30).run()
    assert not app.exception
    assert app.metric[2].value == '−$1.07'
    assert len(app.table[0].value) == 2
    app.number_input[3].set_value(0.0)
    app.number_input[4].set_value(0.0).run()
    assert app.metric[2].value == '$0.50' and len(app.success) == 1
    app.number_input[3].set_value(.77)
    app.number_input[4].set_value(.80)
    app.radio[0].set_value('Venues may decide differently').run()
    assert app.metric[2].value == '−$101.07'
    assert list(app.table[0].value['Net profit']) == ['−$1.07','−$1.07','$98.93','−$101.07']
    assert not app.exception
