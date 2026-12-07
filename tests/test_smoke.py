from wsa_tdd import hello


def test_hello_returns_greeting():
    assert hello() == "Hello from wsa-tdd!"
