const OrderModel = require('../models/order.model');

class OrderController {
  async createOrder(req, res) {
    try {
      const { items, shippingAddress } = req.body;
      if (!items || items.length === 0) {
        return res.status(400).json({ success: false, message: 'Order must have at least one item' });
      }
      const totalAmount = items.reduce((sum, item) => sum + (item.price * item.quantity), 0);
      const order = await OrderModel.create(req.user.id, items, totalAmount, shippingAddress);
      res.status(201).json({ success: true, message: 'Order placed successfully', data: order });
    } catch (error) {
      console.error('Create order error:', error);
      res.status(500).json({ success: false, message: 'Internal server error' });
    }
  }

  async getUserOrders(req, res) {
    try {
      const orders = await OrderModel.findByUserId(req.user.id);
      res.json({ success: true, data: orders });
    } catch (error) {
      console.error('Get orders error:', error);
      res.status(500).json({ success: false, message: 'Internal server error' });
    }
  }

  async getOrderById(req, res) {
    try {
      const order = await OrderModel.findById(req.params.id);
      if (!order) return res.status(404).json({ success: false, message: 'Order not found' });
      res.json({ success: true, data: order });
    } catch (error) {
      console.error('Get order error:', error);
      res.status(500).json({ success: false, message: 'Internal server error' });
    }
  }
}

module.exports = new OrderController();
