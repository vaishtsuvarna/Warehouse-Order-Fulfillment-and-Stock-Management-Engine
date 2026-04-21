import unittest
from src.validator import validate_order
from src.engine    import process_order, fulfill_orders


def make_products():
    """Returns a fresh copy of a sample products catalogue for each test."""
    return {
        'P001': {'product_name': 'Widget A',  'available_stock': 100, 'price': 10.0},
        'P002': {'product_name': 'Gadget B',  'available_stock': 5,   'price': 25.0},
        'P003': {'product_name': 'Doohickey', 'available_stock': 0,   'price': 5.0},
    }


def make_order(order_id='ORD001', product_id='P001',
               quantity='10', order_date='2024-06-01'):
    """Returns a minimal valid order dict with overridable fields."""
    return {
        'order_id':   order_id,
        'product_id': product_id,
        'quantity':   quantity,
        'order_date': order_date
    }

#tests
class TestWarehouseFulfillment(unittest.TestCase):

    def test_invalid_product_rejected(self):
        # Orders referencing a product_id not in the catalogue must be REJECTED.
        products = make_products()
        order    = make_order(product_id='P999')   # P999 doesn't exist

        is_valid, reason = validate_order(order, products)

        self.assertFalse(is_valid,
            "Expected validation to FAIL for unknown product")
        self.assertIn('P999', reason,
            "Rejection reason should mention the missing product ID")

    
    def test_negative_quantity_rejected(self):
      # Orders with quantity ≤ 0 must be REJECTED.
        products = make_products()

        # Zero quantity
        order_zero = make_order(quantity='0')
        is_valid_zero, reason_zero = validate_order(order_zero, products)
        self.assertFalse(is_valid_zero,
            "Quantity=0 should fail validation")

        # Negative quantity
        order_neg = make_order(quantity='-5')
        is_valid_neg, reason_neg = validate_order(order_neg, products)
        self.assertFalse(is_valid_neg,
            "Quantity=-5 should fail validation")

    def test_stock_deduction(self):
        # When an order is fulfilled, the available_stock for that product must be reduced by the quantity filled.
        products = make_products()          
        order    = make_order(product_id='P001', quantity='30')

        result = process_order(order, products)

        self.assertEqual(result['status'], 'FULFILLED')
        self.assertEqual(result['quantity_filled'], 30)
        self.assertEqual(products['P001']['available_stock'], 70,   
            "Stock should have been reduced by the fulfilled quantity")

    
    def test_partial_fulfillment(self):
        # When quantity > available_stock, the order must be PARTIAL,
        products = make_products()         
        order    = make_order(product_id='P002', quantity='20')

        result = process_order(order, products)

        self.assertEqual(result['status'], 'PARTIAL')
        self.assertEqual(result['quantity_filled'], 5,
            "Should ship exactly what's in stock")
        self.assertEqual(result['quantity_short'], 15,
            "Shortfall should be quantity_ordered - quantity_filled")
        self.assertEqual(products['P002']['available_stock'], 0,
            "Stock should be zeroed after partial shipment")

    
    def test_full_fulfillment(self):
        # When quantity ≤ available_stock, the order must be FULFILLED,
        products = make_products()        
        order    = make_order(product_id='P001', quantity='50')

        result = process_order(order, products)

        self.assertEqual(result['status'], 'FULFILLED')
        self.assertEqual(result['quantity_filled'], 50)
        self.assertEqual(result['quantity_short'],  0)
        self.assertAlmostEqual(result['total_value'], 500.0,
            msg="total_value should be quantity_filled × price")
        self.assertEqual(products['P001']['available_stock'], 50)


#integration test for batch processing
class TestFulfillOrdersBatch(unittest.TestCase):

    def test_mixed_batch(self):
        """
        A batch with one valid+fulfilled, one partial, and one invalid order
        should produce the correct statuses for all three.
        """
        products = make_products()
        orders = [
            make_order('O1', 'P001', '10',  '2024-01-01'),  # → FULFILLED
            make_order('O2', 'P002', '20',  '2024-01-02'),  # → PARTIAL (only 5 in stock)
            make_order('O3', 'PXXX', '5',   '2024-01-03'),  # → REJECTED (no such product)
        ]

        results = fulfill_orders(orders, products)
        statuses = {r['order_id']: r['status'] for r in results}

        self.assertEqual(statuses['O1'], 'FULFILLED')
        self.assertEqual(statuses['O2'], 'PARTIAL')
        self.assertEqual(statuses['O3'], 'REJECTED')


if __name__ == '__main__':
    unittest.main(verbosity=2)