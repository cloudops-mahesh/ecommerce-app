const express = require('express');
const router = express.Router();
const OrderController = require('../controllers/order.controller');
const authMiddleware = require('../middleware/auth.middleware');

router.use(authMiddleware);
router.post('/', OrderController.createOrder.bind(OrderController));
router.get('/', OrderController.getUserOrders.bind(OrderController));
router.get('/:id', OrderController.getOrderById.bind(OrderController));

module.exports = router;
