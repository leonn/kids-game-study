import sys
from unittest.mock import MagicMock

# Mock pygame before importing dragon_fighters
mock_pygame = MagicMock()
sys.modules['pygame'] = mock_pygame

import dragon_fighters

def test_freeza_transformations():
    # Setup Freeza fighter
    freeza_char = next(c for c in dragon_fighters.CHARACTERS if c['name'] == 'Freeza')
    f = dragon_fighters.Fighter(0, 0, freeza_char, 1)
    
    print(f"Initial color: {f.color}")
    assert f.color == (245, 245, 255), f"Expected (245, 245, 255), got {f.color}"
    
    # Transform to Golden
    f.transform()
    print(f"Golden color: {f.color}")
    assert f.color == (255, 215, 0), f"Expected (255, 215, 0), got {f.color}"
    
    # Transform to Black
    f.transform()
    print(f"Black color: {f.color}")
    assert f.color == (40, 40, 40), f"Expected (40, 40, 40), got {f.color}"
    
    print("Test passed!")

if __name__ == "__main__":
    try:
        test_freeza_transformations()
    except Exception as e:
        print(f"Test failed: {e}")
        sys.exit(1)
