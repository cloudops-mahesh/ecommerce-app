const redisClient = require('../config/redis');

class CartController {
  async getCart(req, res) {
    try {
      const cartData = await redisClient.get(`cart:${req.user.id}`);
      const cart = cartData ? JSON.parse(cartData) : { items: [], total: 0 };
      res.json({ success: true, data: cart });
    } catch (error) {
      console.error('Get cart error:', error);
      res.status(500).json({ success: false, message: 'Internal server error' });
    }
  }

  async addToCart(req, res) {
    try {
      const { productId, name, price, quantity = 1 } = req.body;
      const cartKey = `cart:${req.user.id}`;
      const cartData = await redisClient.get(cartKey);
      const cart = cartData ? JSON.parse(cartData) : { items: [], total: 0 };

      const existingItem = cart.items.find(item => item.productId === productId);
      if (existingItem) {
        existingItem.quantity += quantity;
        existingItem.subtotal = existingItem.price * existingItem.quantity;
      } else {
        cart.items.push({ productId, name, price, quantity, subtotal: price * quantity });
      }

      cart.total = cart.items.reduce((sum, item) => sum + item.subtotal, 0);
      cart.updatedAt = new Date().toISOString();
      await redisClient.setEx(cartKey, 604800, JSON.stringify(cart));
      res.json({ success: true, message: 'Item added to cart', data: cart });
    } catch (error) {
      console.error('Add to cart error:', error);
      res.status(500).json({ success: false, message: 'Internal server error' });
    }
  }

  async removeFromCart(req, res) {
    try {
      const cartKey = `cart:${req.user.id}`;
      const cartData = await redisClient.get(cartKey);
      if (!cartData) return res.status(404).json({ success: false, message: 'Cart not found' });

      const cart = JSON.parse(cartData);
      cart.items = cart.items.filter(item => item.productId !== parseInt(req.params.productId));
      cart.total = cart.items.reduce((sum, item) => sum + item.subtotal, 0);
      cart.updatedAt = new Date().toISOString();
      await redisClient.setEx(cartKey, 604800, JSON.stringify(cart));
      res.json({ success: true, message: 'Item removed', data: cart });
    } catch (error) {
      console.error('Remove from cart error:', error);
      res.status(500).json({ success: false, message: 'Internal server error' });
    }
  }

  async clearCart(req, res) {
    try {
      await redisClient.del(`cart:${req.user.id}`);
      res.json({ success: true, message: 'Cart cleared', data: { items: [], total: 0 } });
    } catch (error) {
      console.error('Clear cart error:', error);
      res.status(500).json({ success: false, message: 'Internal server error' });
    }
  }
}

module.exports = new CartController();
