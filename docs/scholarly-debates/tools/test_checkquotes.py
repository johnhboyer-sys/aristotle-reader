from checkquotes import find, main
P = ['Being is said in many ways, but with refer-\nence to one', 'and a single nature. It is not said homonymously.']
def test():
    assert find('said in many ways, but with reference to one', P, 1)
    assert find('with reference to one and a single nature', P, 1)          # runs over the page
    assert find('Being is said ... reference to one', P, 1)
    assert not find('Being is not said in many ways', P, 1)                 # one word wrong
    assert not find('reference to one ... Being is said', P, 1)             # wrong order
    assert not find('It is not said homonymously', P, 1)                    # wrong page
    assert main([]) == 1                                                    # examined nothing
if __name__ == '__main__': test(); print('ok')
