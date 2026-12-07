from wsa_tdd import hello


def test_hello_returns_greeting():
    # Act
    greeting = hello()

    # Assert
    assert greeting == "Hello from wsa-tdd!"
