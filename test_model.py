"""Run from the project root after dependency setup."""
from scripts.model import calc

def test_combinations():
    for cls in range(1,5):
        for number in range(1,71):
            values = calc(cls,number)
            assert values['n'] == cls + 2
            assert len(values['axes']) == cls + 3
            assert len(values['centers']) == cls + 2
            assert values['checks']
    for cls,number in [(0,4),(5,4),(1,0),(1,71)]:
        try:
            calc(cls,number)
        except ValueError:
            continue
        raise AssertionError((cls,number))

if __name__ == '__main__':
    test_combinations()
    print('280 combinations and 4 boundary cases passed.')
