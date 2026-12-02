import unittest
from model_config import ordered_names, generate_config

class ModelConfigTests(unittest.TestCase):
    def test_numeric_order(self):
        names = {str(i): f'class {i}' for i in reversed(range(12))}
        self.assertEqual(ordered_names(names), [f'class {i}' for i in range(12)])
    def test_defaults(self):
        self.assertEqual(generate_config({'confidence': .25, 'classes': []}, {0:'Sneaker'}) , {'confidence': .25, 'classes':[{'prompt':'Sneaker','en':'Sneaker','de':'Sneaker'}]})
    def test_overrides(self):
        config = {'classes':[{'prompt':'Boot','de':'Stiefel'}, {'prompt':'obsolete','en':'Old'}]}
        result = generate_config(config, {1:'Boot',0:'Sneaker'})
        self.assertEqual([x['prompt'] for x in result['classes']], ['Sneaker','Boot'])
        self.assertEqual(result['classes'][1]['de'],'Stiefel')
        self.assertEqual(result['classes'][1]['en'],'Boot')
        self.assertEqual(config['classes'][0]['prompt'],'Boot')
    def test_invalid_names(self):
        for names in ({1:'Boot'}, [], [''], ['Boot','Boot'], {0:'A','0':'B'}):
            with self.subTest(names=names), self.assertRaises(ValueError):
                ordered_names(names)

if __name__ == '__main__': unittest.main()
