const express = require('express');
const router = express.Router();
const CartController = require('../controllers/cart.controller');
const authMiddleware = require('../middleware/auth.middleware');

router.use(authMiddleware);
router.get('/', CartController.getCart.bind(CartController));
router.post('/add', CartController.addToCart.bind(CartController));
router.delete('/remove/:productId', CartController.removeFromCart.bind(CartController));
router.delete('/clear', CartController.clearCart.bind(CartController));

module.exports = router;
